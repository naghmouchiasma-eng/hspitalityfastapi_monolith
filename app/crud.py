from sqlalchemy.orm import Session # import session de SQLAchemy(représete une connexion active à la BDD, ttes ls opération DB(query,insert,commit) passent par elle)
from fastapi import HTTPException #permet de lever des erreurs HTTP propres à FastAPI(exple:404, 400, 500 avec message clair pour le client)
from app.models import Hotel, Room, Customer, Reservation#importe les modèles SQLAlchemy(chaque classe correspond à une table en base de données)
from .schemas import CustomerCreate, ReservationCreate, ReservationUpdate #Importe les schémas Pydantic (utilisés pour valider les données entrantes (POST / PATCH))
#fonction pour récupérer tous les hotels(db est la session SQLAlchemy injectée par FastAPI)
def get_hotels(db: Session):
    return db.query(Hotel).all()#retourne une liste d’objets hotel(SELECT * FROM hotel;)

def get_hotel(db: Session, hotel_id: int):#récupère un hotel spécifique par son id
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()#filtre sur l’id, .first() retourne : l’objet trouvé ou None si inexistant.
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")#si l’hotel n’existe pas :renvoie une erreur HTTP 404, arrêt immédiat de la requête.
    return hotel #retourne l’objet Hotel trouvé

# --- Customers ---
def create_customer(db: Session, customer: CustomerCreate):#crée un nouveau client,customer est un schéma Pydantic validé.
    db_customer = Customer(full_name=customer.full_name, email=customer.email)#création d’un objet SQLAlchemy Customer,les valeurs viennent du schéma Pydantic
    db.add(db_customer)#ajoute l’objet à la session (pas encore en base)
    db.commit()#exécute réellement l’INSERT en base
    db.refresh(db_customer)#recharge l’objet depuis la DB, utile pour récupérer :id, valeurs générées automatiquement
    return db_customer#retourne le client créé

def get_customer(db: Session, customer_id: int):#récupère un client par son id
    customer = db.query(Customer).filter(Customer.id == customer_id).first()#requête SQL filtrée
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")#erreur si client inexistant.
    return customer

# --- Rooms ---
def get_available_room(db: Session, hotel_id: int, room_type: str):#cherche une chambre disponible selon :hotel, type de chambre
   
#    #----------------------------------------------
#      #      room = (
#         db.query(Room) *****Début de la requête SQL.
#           .filter(
#            Room.hotel_id == hotel_id,**************Chambre appartenant à l’hôtel donné.
#            Room.type.ilike(f"%{room_type}%"), **************Filtrage insensible à la casse (ILIKE).Permet : "single", "Single", "SINGLE".
#            Room.status == "available"  ***** Seulement les chambres disponibles.
#             )
#            .order_by(Room.price.asc()) ****Trie par prix croissant.Prend la moins chère disponible.
#            .with_for_update()  *****Verrou SQL (important en production).Empêche deux réservations simultanées sur la même chambre.  
#            .first()*****Prend la première chambre correspondante.
#            )
#  return room ******Retourne la chambre ou None.
   
   
   
    room = (
        db.query(Room)
        .filter(             
            Room.hotel_id == hotel_id,
            Room.type.ilike(f"%{room_type}%"),                     
            Room.status == "available"
        )
        .order_by(Room.price.asc())
        .with_for_update()  # prevents double booking in concurrency
        .first()
    )
    return room

# --- Reservations ---
def create_reservation(db: Session, data: ReservationCreate):#crée une réservation,data est validée par Pydantic
    customer = get_customer(db, data.customer_id)#vérifie que le client existe, réutilisation d’une fonction
    room = get_available_room(db, data.hotel_id, data.type)#cherche une chambre disponible
    if not room:# Aucune chambre libre--> erreur.
        raise HTTPException(status_code=404, detail="No room available")
    
    #-------------------création de l’objet Reservation.lien client <-> chambre.Statut par défaut : confirmé. room.status = "reserved",Mise à jour immédiate de la chambre.Empêche une autre réservation.#
    reservation = Reservation(
        customer_id=data.customer_id,
        room_id=room.id,
        check_in=data.check_in,
        check_out=data.check_out,
        status="confirmed"
    )
    room.status = "reserved"

    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation

def get_reservation(db: Session, reservation_id: int):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation

def update_reservation(db: Session, reservation_id: int, data: ReservationUpdate):
    reservation = get_reservation(db, reservation_id)
    reservation.status = data.status
    if data.status == "cancelled":
        reservation.room.status = "available"
    db.commit()
    db.refresh(reservation)
    return reservation

def delete_reservation(db: Session, reservation_id: int):
    reservation = get_reservation(db, reservation_id)
    reservation.room.status = "available"
    db.delete(reservation)
    db.commit()
    return {"message": "Reservation deleted successfully"}
