from fastapi import FastAPI
from router import auth, todos, admin, users
from database import engine
import db_models

app = FastAPI(title='Todo API')

db_models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)
