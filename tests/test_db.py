from database import SessionLocal
from models import Room

db = SessionLocal()

# room = db.query(Room).filter(
#     Room.hotel_id == 1,
#     Room.type.ilike("double"),
#     Room.status.ilike("available")
# ).first()
# print(room)
rooms=db.query(Room).all()
for r in rooms:
    print(r.id, r.hotel_id, r.room_number, r.type, r.price, r.status)




