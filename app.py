# Imports for API models, database access, validation, and framework dependencies.
from typing import Annotated, List
from database import engine, get_db
import models, schemas, auth
from auth import get_current_user

from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException, Query, Response, status



# Create any database tables that do not already exist.
models.Base.metadata.create_all(bind=engine)

# Initialize the FastAPI application.
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Fine for local testing; lock this down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connect the auth routes to your main app
app.include_router(auth.router)

# Create a todo item
@app.post("/todos", status_code=status.HTTP_201_CREATED)
def create_item(todo: schemas.Item, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    new_todo = models.Todo(
        title = todo.title,
        description=todo.description,
        owner_id=current_user.id
    )
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
 
    return {"id": new_todo.id, "title": new_todo.title, "description": new_todo.description}

# Return a page of todo items using the requested page and limit values.
@app.get("/todos")
def read_item(
    page: int = Query(1, ge=1), 
    limit: int = Query(10, ge=1), 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
    ):
    offset = (page - 1)* limit
    todos = db.query(models.Todo).filter(models.Todo.owner_id == current_user.id).offset(offset).limit(limit).all()
    return todos

# Update a todo's title and description.
@app.put("/todos/{item_id}")
def update_item(
    item_id: int,
    todo: schemas.Item, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # 1. Retrieve the existing todo from the database
    db_todo = db.query(models.Todo).filter(models.Todo.id == item_id, models.Todo.owner_id == current_user.id).first()
    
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
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_todo = db.query(models.Todo).filter(models.Todo.id == item_id, models.Todo.owner_id == current_user.id).first()

    if not db_todo:
            raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(db_todo)
    db.commit()

    return Response(status_code=204)