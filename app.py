# Imports for API models, database access, validation, and framework dependencies.
from typing import Annotated, List
from database import engine, Base, SessionLocal
import models, schemas


from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel


# Create any database tables that do not already exist.
Base.metadata.create_all(bind=engine)

# Initialize the FastAPI application.
app = FastAPI()


# Provide a database session to each request and close it afterward.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Register a new user after checking that the email is not already in use.
# TODO: Hash the password before storing it and return an authentication token.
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


# Validate the supplied credentials and return a token when authentication succeeds.
# TODO: Replace the echo response with real credential validation and token generation.
@app.post("/login/{item_id}")
async def login_item(email:str, password:str):
    return {"email": email, "password": password}


# Return a page of todo items using the requested page and limit values.
@app.get("/todos/{item_id}")
def read_item(page: int = 1, limit: int = 10):
    return items_db[page: page + limit]

# Update a todo's title and description.
@app.put("/todos/{item_id}")
def update_item(title: str, description: str):
    return {"title": title, "description": description}

# Delete the todo identified by the supplied item ID.
@app.delete("/todos/{item_id}", status_code=204)
def delete_item(item: int):
    return {}