from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
import logging

logger = logging.getLogger("EarthScienceAGI")

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    # Attempt to enable PostGIS
    with engine.begin() as conn:
        try:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            logger.info("Database extensions (postgis, vector) enabled successfully.")
        except Exception as e:
            logger.warning(f"Could not enable PostGIS or Vector extensions. Ensure database has permissions. Error: {e}")
            
    # Create all tables defined in models.py
    # Importing models inside init_db to avoid circular imports
    from app.db.models import User, ResearchJob, SimulationLog, Hypothesis, FieldExperiment
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified/created.")
