from sqlmodel import create_engine, Session, SQLModel
from app.core.config import get_settings

settings = get_settings()

# Cambiar DATABASE_URL por database_url (minúsculas)
engine = create_engine(
    settings.database_url,  
    echo=False,
    pool_pre_ping=True,
    pool_recycle=300,
)

def create_db_and_tables():
    """Crea las tablas de la base de datos"""
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session