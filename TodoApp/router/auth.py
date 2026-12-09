from datetime import timedelta, timezone, datetime
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from starlette import status
from starlette.responses import JSONResponse
from models import Users
from passlib.context import CryptContext
from database import sessionLocal
from router.todos import dbDependency
from jose import jwt

router = APIRouter()


class CreateUserReq(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str
    role: str


SECRET_KEY = '5b4b85c1db36a89575c53e6ecb55e8305a2684c6e4b4e1d8d3f0d806d6d5c8d2'
ALGORITHM = 'HS256'


class Token(BaseModel):
    access_token: str
    token_type: str


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


def authenticate_user(username: str, password: str, db: dbDependency):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if bcrypt_context.verify(password, user.hashed_password):
        return True
    return False


def create_access_token(username: str, user_id: int, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


@router.post("/register", status_code=status.HTTP_201_CREATED)
def create_user(user: CreateUserReq, db: dbDependency):
    user_model = Users(
        email=user.email,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role,
        hashed_password=bcrypt_context.hash(user.password),
        is_active=True,
    )
    db.add(user_model)
    db.commit()
    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=f"User of email {user_model.email} got registered",
    )


@router.post("/token", status_code=status.HTTP_200_OK, response_model=Token)
def login_to_get_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: dbDependency,
):
    is_auth = authenticate_user(form_data.username, form_data.password, db)
    user = db.query(Users).filter(Users.username == form_data.username).first()
    if not is_auth:
        raise HTTPException(status_code=404, detail="Incorrect username or password")
    token = create_access_token(
        username=user.username,
        user_id=user.id,
        expires_delta=timedelta(minutes=20),
    )
    return {
        'access_token': token,
        'token_type': "bearer",
    }
