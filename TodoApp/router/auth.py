from datetime import timedelta, timezone, datetime
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette import status
from starlette.responses import JSONResponse
from models import Users
from passlib.context import CryptContext
from database import sessionLocal
from jose import jwt, JWTError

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


SECRET_KEY = '5b4b85c1db36a89575c53e6ecb55e8305a2684c6e4b4e1d8d3f0d806d6d5c8d2'
ALGORITHM = 'HS256'
oauth_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")


class Token(BaseModel):
    access_token: str
    token_type: str


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


dbDependency = Annotated[Session, Depends(get_db)]


def authenticate_user(username: str, password: str, db: dbDependency):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if bcrypt_context.verify(password, user.hashed_password):
        return True
    return False


def create_access_token(
    username: str,
    user_id: int,
    role: str,
    expires_delta: timedelta,
):
    encode = {'sub': username, 'id': user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get('sub')
        user_id = payload.get('id')
        role = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(
                status_code=400,
                detail="Could not validate credentials",
            )
        return {"username": username, "id": user_id, "role": role}

    except JWTError as e:
        raise HTTPException(status_code=400, detail=str(e))


bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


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
