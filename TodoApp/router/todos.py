from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from starlette import status
from database import sessionLocal
from router.auth import get_current_user
from models import Todo, Users

router = APIRouter()


class TodoReq(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    completed: bool = Field(default=False)


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


dbDependency = Annotated[Session, Depends(get_db)]
userDependency = Annotated[dict, Depends(get_current_user)]


@router.get("/", status_code=status.HTTP_200_OK)
def home():
    return 'Welcome to Todo API'


@router.get("/todos", status_code=status.HTTP_200_OK)
def read_todos(user: userDependency, db: dbDependency):
    return db.query(Todo).filter(Todo.owner_id == user.get('id')).all()


@router.get("/todos/{id}", status_code=status.HTTP_200_OK)
def read_todo_by_id(user: userDependency, db: dbDependency, id: int = Path(gt=0)):
    todo_model = db.query(Todo).filter(Todo.id == id).first()
    if user is None:
        raise HTTPException(status_code=401)
    if todo_model is not None:
        if todo_model.owner_id == user.get('id'):
            return todo_model
        raise HTTPException(
            status_code=401,
            detail=f'Todo of id {id} not associated with user {user.get('username')}',
        )
    raise HTTPException(status_code=404, detail=f"Todo of id {id} not found")


@router.post('/todos', status_code=status.HTTP_201_CREATED)
def create_todo(user: userDependency, db: dbDependency, todo: TodoReq):
    if user is None:
        raise HTTPException(status_code=401, detail='User not authenticated')
    todo_model = Todo(**todo.model_dump(), owner_id=user.get('id'))
    db.add(todo_model)
    db.commit()


@router.put("/todos/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_todo_by_id(
    user: userDependency,
    db: dbDependency,
    todo: TodoReq,
    id: int = Path(gt=0),
):
    if user is None:
        raise HTTPException(status_code=401)
    todo_model = db.query(Todo).filter(Todo.id == id).first()
    is_admin: bool = True if user.get('role') == 'admin' else False
    if todo_model is None:
        raise HTTPException(status_code=404, detail=f'Todo of id {id} not found')
    if is_admin:
        todo_model.title = todo.title
        todo_model.description = todo.description
        todo_model.priority = todo.priority
        todo_model.completed = todo.completed
        db.commit()
    elif todo_model.owner_id != user.get('id'):
        raise HTTPException(
            status_code=401,
            detail=f'Todo of id {id} not associated with user {user.get('username')}',
        )
    todo_model.title = todo.title
    todo_model.description = todo.description
    todo_model.priority = todo.priority
    todo_model.completed = todo.completed
    db.commit()


@router.delete('/todos/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_todo_by_id(user: userDependency, db: dbDependency, id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401)
    todo_model = db.query(Todo).filter(Todo.id == id).first()
    is_admin: bool = True if user.get('role') == 'admin' else False
    if todo_model is None:
        raise HTTPException(status_code=404, detail=f'todo of id {id} not found')
    if is_admin:
        db.query(Todo).filter(Todo.id == id).delete()
        db.commit()
    elif todo_model.owner_id != user.get('id'):
        raise HTTPException(
            status_code=401,
            detail=f'Todo of id {id} not associated with user {user.get('username')}', )
    db.query(Todo).filter(Todo.id == id).delete()
    db.commit()
