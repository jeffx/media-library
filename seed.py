from app.db import SessionLocal
from app.models import MediaType, Location, Tag

def seed():
    with SessionLocal() as session:
        if session.query(MediaType).count() == 0:
            session.add_all([
                MediaType(id=1, code='CD', label='Compact Disc'),
                MediaType(id=2, code='DVD', label='DVD Video'),
                MediaType(id=3, code='BLURAY', label='Blu-ray'),
                MediaType(id=4, code='BOOK', label='Book'),
                MediaType(id=5, code='VINYL', label='Vinyl Record'),
            ])
        if session.query(Location).count() == 0:
            session.add_all([
                Location(name='Living Room Shelf'),
                Location(name='Office Shelf'),
                Location(name='Storage Box 1'),
            ])
        if session.query(Tag).count() == 0:
            session.add_all([
                Tag(name='Metal'), Tag(name='Sci-Fi'), Tag(name='Comedy'), Tag(name='Classics'),
            ])
        session.commit()

if __name__ == '__main__':
    seed()
