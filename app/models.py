from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Date #SQLAchemy importe ls types  d colonnes et clésdepuis SQLachemy
from sqlalchemy.orm import relationship #relationship permet de lier es tables coté  ORM
from app.database import Base # Base est la classe mère de tous les modéles ORM

class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    city = Column(String(100))
    stars = Column(Integer)

    rooms = relationship("Room", back_populates="hotel")


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    hotel_id = Column(Integer, ForeignKey("hotels.id"))

    room_number = Column(String(10))
    type = Column(String(20))
    price = Column(Numeric)
    status = Column(String(20))

    hotel = relationship("Hotel", back_populates="rooms")
    reservations = relationship("Reservation", back_populates="room")


class Customer(Base):
    __tablename__ = "customers"  #nom réel de la table customers dns la base hotel_db

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100))
    email = Column(String(100))

    reservations = relationship("Reservation", back_populates="customer")#un client peut faire plusiuers réservations


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))

    check_in = Column(Date)
    checktt_out = Column(Date)
    status = Column(String(20))

    room = relationship("Room", back_populates="reservations")
    customer = relationship("Customer", back_populates="reservations")
