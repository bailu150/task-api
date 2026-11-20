import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

load_dotenv()

database_url = os.getenv("DATABASE_URL")
if database_url is None:
    raise RuntimeError("没有读取到 DATABASE_URL，请检查 .env 文件")

engine = create_engine(database_url)

def get_session():
    with Session(engine) as session:
        yield session