from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from starlette import status

from dependencies import userDependency, dbDependency, bcrypt_context
from models import Users

router = APIRouter(
    prefix='/users',
    tags=['users'],
)


class VerifyPassword(BaseModel):
    current_password: str
    new_password: str


@router.get('/user_info', status_code=status.HTTP_200_OK)
def user_info(user: userDependency, db: dbDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    user_model = db.query(Users).filter(Users.id == user.get('id')).first()
    return {
        'username': user_model.username,
        'name': user_model.first_name + " " + user_model.last_name,
        'email': user_model.email,
        'role': user_model.role,
        'account': 'active' if user_model.is_active else 'inactive',
    }


@router.put('/change_pass', status_code=status.HTTP_204_NO_CONTENT)
def change_password(password: VerifyPassword, user: userDependency, db: dbDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    user_model = db.query(Users).filter(Users.id == user.get('id')).first()
    if not bcrypt_context.verify(password.current_password, user_model.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Incorrect password',
        )
    if bcrypt_context.verify(password.new_password, user_model.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='You can not change the same password as last!',
        )
    user_model.hashed_password = bcrypt_context.hash(password.new_password)
    db.commit()
