from pydantic import BaseModel

# Schema for creating an item (input model)
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str
    
# Schema for reading/returning an item (output model)
class Item(BaseModel):
    title: str
    description: str
    class Config:
        # Enable ORM mode to allow Pydantic to read data from SQLAlchemy ORM objects
        orm_mode = True # For Pydantic v1.x
        # from_attributes = True # For Pydantic v2.x (use this if you have Pydantic v2+)