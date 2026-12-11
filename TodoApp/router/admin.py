from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette import status
from database import sessionLocal
from models import Todo, Users
from router.auth import get_current_user, CreateUserReq, bcrypt_context

router = APIRouter(
    prefix='/admin',
    tags=['admin'],
)


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


dbDependency = Annotated[Session, Depends(get_db)]
userDependency = Annotated[dict, Depends(get_current_user)]


@router.get('/todos', status_code=status.HTTP_200_OK)
def read_todos(user: userDependency, db: dbDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f'{user.get('username')} not an admin',
        )
    return db.query(Todo).all()


@router.delete('/todos/{todo_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, db: dbDependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f'{user.get('username')} not an admin',
        )
    todo_model = db.query(Todo).filter(Todo.id == todo_id).first()
    if todo_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Todo of id {todo_id} does not exists',
        )
    db.query(Todo).filter(Todo.id == todo_id).delete()
    db.commit()


@router.get('/users', status_code=status.HTTP_200_OK)
def all_users(user: userDependency, db: dbDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f'{user.get('username')} not an admin',
        )
    return db.query(Users).all()


@router.put('/users/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
def update_user(
    user_id: int,
    user_req: CreateUserReq,
    user: userDependency,
    db: dbDependency,
):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f'{user.get('username')} not an admin',
        )
    user_model = db.query(Users).filter(Users.id == user_id).first()
    if user_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'User of id {user_id} does not exists',
        )
    user_model.username = user_req.username
    user_model.email = user_req.email
    user_model.hashed_password = bcrypt_context.hash(user_req.password)
    user_model.role = user_req.role
    user_model.first_name = user_req.first_name
    user_model.last_name = user_req.last_name
    db.commit()


@router.delete('/users/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: dbDependency, user: userDependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    if user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f'{user.get('username')} not an admin',
        )
    user_model = db.query(Users).filter(Users.id == user_id).first()
    if user_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'User of id {user_id} does not exists',
        )
    db.query(Users).filter(Users.id == user_id).delete()
    db.commit()
