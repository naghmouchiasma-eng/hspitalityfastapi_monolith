import os#permet de manipuler le système de fichiers (dossiers, chemins, création de fichiers)
import pandas as pd#importe pandas, bibliothèque pour manipulation de données tabulaires (DataFrame, CSV, SQL…)
from sqlalchemy import create_engine#create_engine crée une connexion à une base de données SQL. on va connecter PostgreSQL à pandas.

engine = create_engine("postgresql+psycopg2://postgres:1234@localhost:5432/hotel_db")#Crée un engine SQLAlchemy pour PostgreSQL.Format :dialect+driver://username:password@host:port/dbname (user = postgres,password = 1234,host = localhost,port = 5432,DB = hotel_db)
# Dossier de sortie CSV
CSV_OUTPUT_DIR = "reports/csv"#variable qui définit le dossier où on va sauvegarder les CSV
os.makedirs(CSV_OUTPUT_DIR, exist_ok=True)#Crée le dossier reports_csv si il n’existe pas,exist_ok=True empêche l’erreur si le dossier existe déjà.
def load_data():#fonction pour charger les tables reservations et rooms depuis PostgreSQL.
    df_res = pd.read_sql("SELECT * FROM reservations", engine)#retourne un DataFrame pandas
    df_rooms = pd.read_sql("SELECT * FROM rooms", engine)

    df_res["check_in"] = pd.to_datetime(df_res["check_in"])#Convertit les colonnes check_in et check_out en type datetime,utile pour calculer le nombre de nuits, filtrer par date
    df_res["check_out"] = pd.to_datetime(df_res["check_out"])

    return df_res, df_rooms # retourne 2 DataFrames



def calculate_occupancy_rate(df_rooms):#fonction qui calcule le taux d’occupation d’un hotel
    total_rooms = len(df_rooms)#nombre total de chambres
    if total_rooms == 0:
        return 0

    reserved_rooms = len(df_rooms[df_rooms.status == "reserved"])#compte le nombre de chambres réservées
    return round((reserved_rooms / total_rooms) * 100, 2)#calcule le pourcentage d’occupation,round(..., 2) → 2 décimales.


def calculate_revenue(df_res, df_rooms):#calcule le revenu total généré par toutes les réservations
    df = df_res.merge(#Fusionne reservations et rooms pour obtenir :le prix de chaque chambre,le nombre de nuits,suffixes évite les collisions de noms de colonnes (id_res, id_room).
        df_rooms,
        left_on="room_id",
        right_on="id",
        suffixes=("_res", "_room")
    )

    df["nights"] = (df["check_out"] - df["check_in"]).dt.days#calcul du nombre de nuits par réservation
    df["revenue"] = df["price"] * df["nights"]#calcul du revenu par réservation.

    return round(df["revenue"].sum(), 2)#somme de tous les revenus -> revenu total


def generate_report():#fonction principale qui génère toutes les métriques
    df_res, df_rooms = load_data()#charge les données depuis la DB

    df = df_res.merge(df_rooms, left_on="room_id", right_on="id", suffixes=("_res", "_room"))#fusion des tables pour avoir les infos complètes sur chaque réservation
    bookings_per_hotel = df.groupby("hotel_id")["id_res"].count().to_dict()#Nombre de réservations par hôtel.groupby("hotel_id") -> regroupe par hôtel, ["id_res"].count() -> compte le nombre de réservations,to_dict()-> retourne un dictionnaire {hotel_id: count}
#liste des chambres disponibles

#regroupe par type (single, double, etc.)

#retourne un dictionnaire {type: count}
    available_rooms = df_rooms[df_rooms.status == "available"]
    available_rooms_by_type = available_rooms.groupby("type")["id"].count().to_dict()

    return {#Retourne un dictionnaire complet avec tous les KPI du jour :
            #réservations par hotel
            #chambres disponibles par type
            #taux d’occupation
            #chiffre d’affaires total
        "bookings_per_hotel": bookings_per_hotel,
        "available_rooms_by_type": available_rooms_by_type,
        "occupancy_rate": calculate_occupancy_rate(df_rooms),
        "revenue": calculate_revenue(df_res, df_rooms),
    }

def generate_csv_report():#crée un fichier CSV avec certains KPI
    report = generate_report()#récupère le dictionnaire du rapport

    df = pd.DataFrame([#crée un DataFrame simple pour le CSV.
                       #chaque KPI devient une ligne.
        {"kpi": "occupancy_rate", "value": report["occupancy_rate"]},
        {"kpi": "revenue", "value": report["revenue"]},
    ])

    file_path = os.path.join(CSV_OUTPUT_DIR, "daily_report.csv")#crée le chemin complet du fichier CSV
    df.to_csv(file_path, index=False)#sauvegarde le DataFrame en CSV
                                     #index=False -> pas de colonne d’index inutile

    return file_path#retourne le chemin du fichier généré


if __name__ == "__main__":#vérifie si le script est exécuté directement (et pas importé).
    print(generate_report())#affiche le rapport complet dans la console
    #print(report)
    print(f"\n CSV files generated in '{CSV_OUTPUT_DIR}'")#message de confirmation à l’écran.
