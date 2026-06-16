from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.config import settings
if "sqlite" in settings.DATABASE_URL:
    from sqlalchemy import String
    def Geometry(geometry_type, srid=4326, **kwargs):
        return String(255)
else:
    from geoalchemy2 import Geometry
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="analyst")  # admin, scientist, analyst
    is_active = Column(Boolean, default=True)

class ResearchJob(Base):
    __tablename__ = "research_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    goal = Column(String, nullable=False)
    region_geojson = Column(JSON, nullable=True)  # Fallback/convenience
    region_geom = Column(Geometry(geometry_type='POLYGON', srid=4326), nullable=True) # PostGIS geom
    scientific_question = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, running, debate, synthesis, completed, failed
    results = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User")
    simulations = relationship("SimulationLog", back_populates="job")
    hypotheses = relationship("Hypothesis", back_populates="job")
    experiments = relationship("FieldExperiment", back_populates="job")

class SimulationLog(Base):
    __tablename__ = "simulation_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("research_jobs.id"))
    type = Column(String, nullable=False)  # groundwater, erosion, geophysics, climate
    parameters = Column(JSON, nullable=False)
    output_data = Column(JSON, nullable=True)
    output_file_path = Column(String, nullable=True)
    run_time_seconds = Column(Float, nullable=True)
    status = Column(String, default="success")  # success, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    job = relationship("ResearchJob", back_populates="simulations")

class Hypothesis(Base):
    __tablename__ = "hypotheses"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("research_jobs.id"))
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    domain = Column(String, nullable=False)  # Geology, Hydrology, Climate, etc.
    supporting_evidence = Column(JSON, nullable=True)  # List of dicts: source, excerpt
    contradictory_evidence = Column(JSON, nullable=True)
    confidence_score = Column(Float, default=0.5)
    assumptions = Column(JSON, nullable=True)
    experiments_needed = Column(JSON, nullable=True)
    data_gaps = Column(JSON, nullable=True)
    citations = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    job = relationship("ResearchJob", back_populates="hypotheses")
    experiments = relationship("FieldExperiment", back_populates="hypothesis")

class FieldExperiment(Base):
    __tablename__ = "field_experiments"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("research_jobs.id"))
    hypothesis_id = Column(Integer, ForeignKey("hypotheses.id"), nullable=True)
    
    title = Column(String, nullable=False)
    # Coordinates of sampling location (Point)
    sampling_geom = Column(Geometry(geometry_type='POINT', srid=4326), nullable=True)
    targets_geojson = Column(JSON, nullable=True)  # List of coordinates
    equipment = Column(JSON, nullable=True)  # List of tools
    sampling_frequency = Column(String, nullable=True)
    budget_usd = Column(Float, nullable=True)
    risk_assessment = Column(JSON, nullable=True)  # List of risk descriptions
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    job = relationship("ResearchJob", back_populates="experiments")
    hypothesis = relationship("Hypothesis", back_populates="experiments")
