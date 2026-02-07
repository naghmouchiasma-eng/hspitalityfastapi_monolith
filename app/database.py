from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    POSTGRES_URL: str

    class Config:
        env_file = ".env"
        extra = "ignore"  # <- ignore les variables que cette classe ne connaît pas

settings = Settings()

engine = create_engine(settings.POSTGRES_URL, echo=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
