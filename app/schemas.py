from pydantic import BaseModel #la classe de base de Pydantic permet la validation automatique des données,conversion json<->objets Python,serialisation des réponses API
from datetime import date #import type date
from typing import List, Optional #optional:e champ peut etre present ou abscent, List: liste d'objets

# =========================
#  HOTEL SCHEMAS
# =========================

class HotelBase(BaseModel):#schéma de base pour un hotel, hérite de BaseModel
    name: str
    city: str
    stars: int


class HotelCreate(HotelBase):#schéma utilisé lors de la création d'un hotel(post), hérite d tous les champs de HotelBase
    pass #signifie qu'aucun champ supplémentaire n'est ajouté 


class HotelResponse(HotelBase): #schéma utilsé pour les réponses API, contient les données envoyées au client
    id: int #identifiant unique de l'hotel, généré par la base de données

    model_config = {"from_attributes": True}#autorise la création du scéma depuis un objet SQLAchemy


# =========================
#  ROOM SCHEMAS
# =========================

class RoomBase(BaseModel):
    room_number: str
    type: str
    price: float
    status: str


class RoomCreate(RoomBase):
    hotel_id: int


class RoomResponse(RoomBase):
    id: int
    hotel_id: int

    model_config = {"from_attributes": True}


# =========================
#  CUSTOMER SCHEMAS
# =========================

class CustomerBase(BaseModel):
    full_name: str
    email: str


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: int

    model_config = {"from_attributes": True}


# =========================
# RESERVATION SCHEMAS
# =========================

#schéma utilisé pour créer une résevation (résevation par le customer)
class ReservationCreate(BaseModel):
    customer_id: int #identifiant du client qui fait la résevation 
    hotel_id: int # identifiant de l'hotel concerné
    type: str # type de chambre demandée
    check_in: date
    check_out: date

# schéma utilsé pour mettre a jour une réservation
class ReservationUpdate(BaseModel):
    check_in: Optional[date] #facultative
    check_out: Optional[date]
    status: Optional[str]

# schéma utilisé pour retourner une réservation au client
class ReservationResponse(BaseModel):
    id: int #Identifiant unique de la réservation
    room: RoomResponse#objet chambre associé à la réservation, schéma imbriqué (relation entre tables)
    status: str #statut actuel de la réservation
    check_in: date
    check_out: date # dates finales de la réservation

    model_config = {"from_attributes": True}