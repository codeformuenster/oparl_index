import os
from sqlmodel import create_engine, Session, SQLModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv(".env")

# Database URL - defaults to local PostgreSQL, can be overridden by .env
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@db:5432/oparl_db")

# Create SQLModel engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=True  # Enable for debugging, disable in production
)

def get_db():
    """Dependency to get DB session"""
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    """Create all database tables"""
    SQLModel.metadata.create_all(engine)