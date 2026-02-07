from fastapi import APIRouter #importe APIRouter.
                              #sert à regrouper des endpoints liés ici au reporting.
                              #permet de garder main.py propre.
from fastapi.responses import FileResponse #importe FileResponse
                                           #sert à retourner un fichier (CSV, PDF, image…) via une API HTTP
                                           #le navigateur ou le client pourra télécharger le fichier.
from app.scripts.report import generate_report,generate_csv_report #importe deux fonctions métier :
                                                               #generate_report() -> retourne un dictionnaire de KPI
                                                               #generate_csv_report() -> génère un fichier CSV et retourne son chemin
                                                               #toute la logique est séparée de l’API (bonne pratique).


router = APIRouter()#crée un routeur FastAPI.
                     #ce routeur sera inclus dans l’application principale avec include_router().

@router.get("/reports/daily")#définit un endpoint HTTP :méthode : GET
                             #URL : /reports/daily
                             #sert à obtenir le rapport journalier en JSON.
def daily_report():#fonction appelée quand l’endpoint est consulté
    return generate_report()#appelle la fonction métier generate_report().
                            #retourne un dictionnaire Python contenant les KPI.
                            #FastAPI : sérialise automatiquement en JSON, renvoie au client.


@router.get("/reports/daily/csv")#définit un endpoint HTTP :méthode : GET
                                 #URL : /reports/daily/csv
                                 #sert à télécharger le rapport journalier au format CSV.
def daily_report_csv():#fonction exécutée lors de l’appel de cet endpoint
    file_path = generate_csv_report()#génère le fichier CSV sur le disque
                                     #file_path contient le chemin complet vers le fichier généré.
    return FileResponse(#retourne une réponse HTTP de type fichier
        path=file_path,#chemin réel du fichier sur le serveur
        filename="daily_report.csv",#nom du fichier tel qu’il sera proposé au client lors du téléchargement
        media_type="text/csv"#Type MIME du fichier
                             #indique au navigateur que c’est un fichier CSV
    )#fin de la réponse FileResponse