from fastapi import FastAPI #importe la classe FastAPI, sert à créer l’application web principale,c’est le cœur de ton backend.
from app.database import engine #importe engine depuis ton module database, engine est l’objet SQLAlchemy qui gère la connexion à la base de données.
from app  import models #importe le fichier models.py.
              #contient toutes les classes SQLAlchemy (tables).
              #l’import est nécessaire pour que SQLAlchemy connaisse tous les modèles.             
from app.api.routers import routers_hotels #importe le routeur qui gère :hotels,clients,réservations,séparation claire par domaine fonctionnel.
from app.api.routers import routers_reports #importe le routeur dédié aux rapports / statistiques.
                                        #contient les endpoints de reporting (JSON, CSV).


from app.auth.routers import auth
app = FastAPI(#crée l’instance de l’application FastAPI
    title="Hotel Reservation API+Reports",#titre officiel de l’API.
                                          #visible dans la documentation Swagger (/docs).
    description="Simple Hospitality REST API with FastAPI",#description de l’API
                                                           #explique le but du service
    version="1.0.0"#version de l’API
                   #utile pour le versioning et la maintenance
)

models.Base.metadata.create_all(bind=engine)#demande à SQLAlchemy :de créer toutes les tables,définies dans models
                                            #bind=engine :précise quelle base de données utiliser.
                                            #a utiliser surtout en développement
                                            #En production, on préfère Alembic (migrations).


app.include_router(routers_hotels.router)#ajoute toutes les routes définies dans routers_hotels.
                                         #rend accessibles les endpoints liés aux hôtels, clients et réservations.
app.include_router(routers_reports.router) #ajoute les routes liées au reporting
                                           #séparation claire entre :API métier, API analytique.
app.include_router(auth.router)
@app.get("/")#définit la route racine de l’API :GET /
def root():#fonction appelée quand quelqu’un accède à /.
    return {"message": "Hotel API is running "}#réponse simple en JSON.
                                               #sert de health check basique pour vérifier que l’API fonctionne.