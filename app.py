from typing import Annotated, List
from database import engine, Base, SessionLocal
import models, schemas


from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel


Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#make sure the email is unique and store the user details in the database. Make sure to hash the password before storing it in the database. Respond with a token that can be used for authentication if the registration is successful.
@app.post("/register")
def register_item(user: schemas.UserRegister, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = models.User(
    name=user.name,
    email=user.email,
    hashed_password=user.password # We'll swap this for real hashing next
)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id,"name": new_user.name, "email": new_user.email}


#This will validate the given email and password, and respond with a token if the authentication is successful.
@app.post("/login/{item_id}")
async def login_item(email:str, password:str):
    return {"email": email, "password": password}


@app.get("/todos/{item_id}")
def read_item(page: int = 1, limit: int = 10):
    return items_db[page: page + limit]

@app.put("/todos/{item_id}")
def update_item(title: str, description: str):
    return {"title": title, "description": description}

@app.delete("/todos/{item_id}", status_code=204)
def delete_item(item: int):
    return {}