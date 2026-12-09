from fastapi import FastAPI
from router import auth, todos
from database import engine
import models

app = FastAPI(title='Todo API')

models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(todos.router)
