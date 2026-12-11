from sqlalchemy import Column, Integer, String
from database import Base

class Item(Base):
    __tablename__ = "items" # Name of the database table
    id = Column(Integer, primary_key=True, index=True) # Primary key, auto-incrementing
    name = Column(String, index=True) # Item name
    description = Column(String, index=True) # Item description

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, index=True, unique=True)
    hashed_password = Column(String)