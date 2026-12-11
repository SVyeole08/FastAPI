from datetime import timedelta, timezone, datetime
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from starlette import status
from starlette.responses import JSONResponse
from dependencies import (
    bcrypt_context,
    dbDependency,
    create_access_token,
)
from models import Users

router = APIRouter(
    prefix='/auth',
    tags=['auth'],
)


class CreateUserReq(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


def authenticate_user(username: str, password: str, db: dbDependency):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if bcrypt_context.verify(password, user.hashed_password):
        return True
    return False


@router.post("/register", status_code=status.HTTP_201_CREATED)
def create_user(user: CreateUserReq, db: dbDependency):
    user_model = Users(
        email=user.email,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        role='user',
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
        role=user.role,
        expires_delta=timedelta(minutes=20),
    )
    return {
        'access_token': token,
        'token_type': "bearer",
    }
