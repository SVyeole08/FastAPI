from database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text


class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(20), unique=True)
    username = Column(String(15), unique=True)
    first_name = Column(String(30))
    last_name = Column(String(30))
    hashed_password = Column(Text)
    is_active = Column(Boolean, default=True)
    role = Column(String(7))
    phone_number = Column(String(14))


class Todo(Base):
    __tablename__ = 'todos'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text)
    description = Column(Text)
    priority = Column(Integer)
    completed = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey('users.id'))
