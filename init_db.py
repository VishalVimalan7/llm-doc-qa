from database import engine, Base
from models import User, Document

Base.metadata.create_all(bind=engine)
print("Tables created successfully!")