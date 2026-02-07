from fastapi import APIRouter, Depends #APIRouter :permet de regrouper des routes API dans un fichier séparé utile pour organiser un projet (users, hotels, reservations…) Depends :mécanisme d’injection de dépendances de FastAPI permet d’injecter automatiquement des objets (ex: DB session)

from sqlalchemy.orm import Session#importe le type Session de SQLAlchemy,sert à typer la session base de données injectée.

import app.crud#importe le fichier crud.py, contient la logique métier + accès base de données, les routes API ne font que déléguer le travail.
from app import schemas#importe les schémas Pydantic, utilisés pour :valider les données reçues, définir le format des réponses API.
from app.database import get_db#importe la fonction get_db.Cette fonction :crée une session SQLAlchemy la ferme après la requête c’est la source officielle de la DB session.
router = APIRouter()#crée un routeur FastAPI.Ce router sera inclus dans main.py avec include_router().
@router.get("/hotels", response_model=list[schemas.HotelResponse])#définit une route HTTP GET /hotels,response_model :impose le format de la réponse,transforme automatiquement les objets ORM en JSON,retourne une liste d’hôtels.
def get_hotels_api(db: Session = Depends(get_db)):#fonction appelée quand l’endpoint est hit.db :est injecté automatiquement via Depends(get_db) type Session
    return crud.get_hotels(db)#appelle la fonction CRUD,séparation claire : API = interface ,CRUD = logique.
@router.get("/hotels/{hotel_id}", response_model=schemas.HotelResponse)#route GET /hotels/{hotel_id}: [{hotel_id} : paramètre dynamique dans l’URL.]
def get_hotel_api(hotel_id: int, db: Session = Depends(get_db)):#hotel_id :extrait automatiquement depuis l’URL,db :session DB injectée.
    return crud.get_hotel(db, hotel_id)#délègue la récupération à la couche CRUD
@router.post("/customers", response_model=schemas.CustomerResponse)#Route POST /customers, Sert à créer un client.Response_model garantit le format de sortie.
def create_customer_api( #customer : corps de la requête JSON,validé automatiquement par Pydantic.db :session DB injectée.
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db)
):
    return crud.create_customer(db, customer)#appelle la logique métier pour créer le client.
@router.get("/customers/{customer_id}", response_model=schemas.CustomerResponse)#Route GET /customers/{customer_id}.Retourne un client précis.
def get_customer_api(#customer_id récupéré depuis l’URL.db injecté.
    customer_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_customer(db, customer_id)#appel direct au CRUD.
@router.post("/reservations", response_model=schemas.ReservationResponse)#Route POST /reservations.Crée une nouvelle réservation.
def create_reservation_api(#reservation :données envoyées par le client,validées par Pydantic.db :session DB
    reservation: schemas.ReservationCreate,
    db: Session = Depends(get_db)
):
    return crud.create_reservation(db, reservation)#création réelle faite dans crud.py.
@router.get("/reservations/{reservation_id}", response_model=schemas.ReservationResponse)#Route GET /reservations/{reservation_id},retourne une réservation spécifique.
def get_reservation_api(#reservation_id récupéré depuis l’URL.db injecté.
    reservation_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_reservation(db, reservation_id)#récupération via CRUD.
@router.put("/reservations/{reservation_id}", response_model=schemas.ReservationResponse)#route PUT /reservations/{reservation_id},mise à jour complète d’une réservation.
def update_reservation_api(#reservation_id :depuis l’URL,data :corps de la requête (données à modifier),db :session DB.
    reservation_id: int,
    data: schemas.ReservationUpdate,
    db: Session = Depends(get_db)
):
    return crud.update_reservation(db, reservation_id, data)#mise à jour réelle dans la couche CRUD
@router.delete("/reservations/{reservation_id}")#Route DELETE /reservations/{reservation_id},supprime une réservation.
def delete_reservation_api(#reservation_id depuis l’URL,db injecté.
    reservation_id: int,
    db: Session = Depends(get_db)
):
    return crud.delete_reservation(db, reservation_id)#suppression effectuée côté CRUD.
