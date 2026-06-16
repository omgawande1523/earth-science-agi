import os
import sys
import socket
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

def check_postgres_running(url: str) -> bool:
    if "postgresql" not in url:
        return False
    try:
        netloc = url.split("@")[-1].split("/")[0]
        if ":" in netloc:
            host, port_str = netloc.split(":")
            port = int(port_str)
        else:
            host = netloc
            port = 5432
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except Exception:
        return False

env_db = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/earthscience")
if "pytest" in sys.modules:
    active_db = "sqlite:///./test.db"
elif env_db.startswith("postgresql") and not check_postgres_running(env_db):
    active_db = "sqlite:///./earthscience.db"
else:
    active_db = env_db

class Settings(BaseSettings):
    PROJECT_NAME: str = "Earth Science AGI"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "earth-science-super-secret-key-321-abc")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Databases
    DATABASE_URL: str = active_db
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    
    # Vector DB
    VECTOR_DB_URL: str = os.getenv("VECTOR_DB_URL", "http://localhost:6333")
    
    # Science APIs / LLM
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY", None)
    NASA_API_KEY: str = os.getenv("NASA_API_KEY", "DEMO_KEY")
    COPERNICUS_USER: Optional[str] = os.getenv("COPERNICUS_USER", None)
    COPERNICUS_PASSWORD: Optional[str] = os.getenv("COPERNICUS_PASSWORD", None)
    
    # Observability
    OTEL_EXPORTER_OTLP_ENDPOINT: str = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    PROMETHEUS_METRICS_PORT: int = 8001
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
