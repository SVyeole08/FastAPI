import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

load_dotenv()

DB_URL = URL.create(
    drivername='mysql+pymysql',
    host='127.0.0.1',
    port=3306,
    username=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS'),
    database=os.getenv('DATABASE'),
)

engine = create_engine(url=DB_URL)
sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
