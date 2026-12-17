# Imports for API models, database access, validation, and framework dependencies.
from typing import Annotated, List
from database import engine, Base, SessionLocal
import models, schemas


from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException, Query, Response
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
@app.post("/login")
async def login_item(email:str, password:str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()

    if not user or user.hashed_password != password:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password")
    return {"message": "Login successful", "email": user.email}

# Create a todo item
@app.post("/todos")
def create_item(todo: schemas.Item, db: Session = Depends(get_db)):
    new_todo = models.Todo(
        title = todo.title,
        description=todo.description
    )
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    # TODO: if token invalid return 401 unuthorized message
    return {"id": new_todo.id, "title": new_todo.title, "description": new_todo.description}

# Return a page of todo items using the requested page and limit values.
@app.get("/todos")
def read_item(
    page: int = Query(1, ge=1), 
    limit: int = Query(10, ge=1), 
    db: Session = Depends(get_db)):
    offset = (page - 1)* limit
    todos = db.query(models.Todo).offset(offset).limit(limit).all()
    return todos

# Update a todo's title and description.
@app.put("/todos/{item_id}")
def update_item(
    item_id: int,
    todo: schemas.Item, 
    db: Session = Depends(get_db)):
    # 1. Retrieve the existing todo from the database
    db_todo = db.query(models.Todo).filter(models.Todo.id == item_id).first()
    
    # 2. Return a 404 error if the item doesn't exist
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # 3. Update the fields on the retrieved database object
    db_todo.title = todo.title
    db_todo.description = todo.description
    
    # 4. Save the changes and refresh the object with updated DB state
    db.commit()
    db.refresh(db_todo)
    return db_todo


# Delete the todo identified by the supplied item ID.
@app.delete("/todos/{item_id}", status_code=204)
def delete_item(
    item_id: int, 
    db: Session = Depends(get_db)):
    db_todo = db.query(models.Todo).filter(models.Todo.id == item_id).first()

    if not db_todo:
            raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(db_todo)
    db.commit()

    return Response(status_code=204)