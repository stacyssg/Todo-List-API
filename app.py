from typing import Annotated
import database

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

items_db = [{"item_name": "Foo"}, {"item_name": "Bar"}, {"item_name": "Baz"}]

class Item(BaseModel):
    name:str
    price:float
    is_offer: bool | None = None

#make sure the email is unique and store the user details in the database. Make sure to hash the password before storing it in the database. Respond with a token that can be used for authentication if the registration is successful.
@app.post("/register/{item_id}")
def register_item(name: str, email:str, password: str):
    return {"name": name, "email": email, "password": password}


#This will validate the given email and password, and respond with a token if the authentication is successful.
@app.post("/login/{item_id}")
async def login_item(email:str, password:str):
    return {"email": email, "password": password, "token": Annotated[str, Depends(oauth2_scheme)]}


@app.get("/todos/{item_id}")
def read_item(page: int = 1, limit: int = 10):
    return items_db[page: page + limit]

@app.put("/todos/{item_id}")
def update_item(title: str, description: str):
    return {"title": title, "description": description}

@app.delete("/todos/{item_id}", status_code=204)
def delete_item(item: int):
    return {}