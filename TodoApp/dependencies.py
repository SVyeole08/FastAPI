from datetime import timedelta, datetime, timezone
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException

from database import sessionLocal

SECRET_KEY = '5b4b85c1db36a89575c53e6ecb55e8305a2684c6e4b4e1d8d3f0d806d6d5c8d2'
ALGORITHM = 'HS256'
oauth_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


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


dbDependency = Annotated[Session, Depends(get_db)]
userDependency = Annotated[dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
