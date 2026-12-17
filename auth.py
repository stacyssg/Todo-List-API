from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext

import models,schemas
from database import get_db

# 1. Create a router instead of a full FastAPI() app
router = APIRouter(
    prefix="/auth",      # Optional: prefixes all routes here with /auth (e.g., /auth/login)
    tags=["Authentication"]
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Helper functions for hashing and verifying
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# Register a new user after checking that the email is not already in use.
# TODO: Hash the password before storing it and return an authentication token.
@router.post("/register")
def register_item(user: schemas.UserRegister, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_pw = hash_password(user.password)
    new_user = models.User(
    name=user.name,
    email=user.email,
    hashed_password=hashed_pw 
)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id,"name": new_user.name, "email": new_user.email}



# Validate the supplied credentials and return a token when authentication succeeds.
# TODO: Replace the echo response with real credential validation and token generation.
@router.post("/login")
async def login_item(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == credentials.email).first()

    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password")
    return {"message": "Login successful", "email": user.email}
