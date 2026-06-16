from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.core.database import get_db
from app.db.models import ResearchJob, Hypothesis, FieldExperiment, SimulationLog
from app.core.security import get_current_user_data, TokenData, RoleChecker
from app.agents.orchestrator import AGIOrchestrator
from app.simulations.engine import SimulationEngine
from app.db.vector_db import vector_db
from app.db.neo4j_db import neo4j_client
from app.agents.literature import literature_agent
import logging

logger = logging.getLogger("EarthScienceAGI")

router = APIRouter(tags=["Earth Science Operations"])

# Request Schemas
class JobCreate(BaseModel):
    goal: str
    region_name: str
    scientific_question: str

class SimulationGroundwaterParams(BaseModel):
    nx: int = 50
    ny: int = 50
    transmissivity: float = 0.05
    storage_coeff: float = 0.001
    initial_head: float = 100.0
    recharge: float = 0.0001
    pumping_wells: List[Dict[str, Any]] = []

class SimulationErosionParams(BaseModel):
    nx: int = 40
    ny: int = 40
    r_factor: float = 150.0
    k_factor: float = 0.28
    c_factor: float = 0.15
    p_factor: float = 0.5

class SimulationSeismicParams(BaseModel):
    receiver_distances: List[float] = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    layer_thicknesses: List[float] = [30.0]
    layer_velocities: List[float] = [1500.0, 3000.0]

class LiteratureUpload(BaseModel):
    title: str
    doi: str
    authors: List[str]
    content: str


# Endpoints

@router.post("/jobs", response_model=Dict[str, Any])
def create_research_job(
    job_in: JobCreate, 
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["scientist", "admin"]))
):
    new_job = ResearchJob(
        goal=job_in.goal,
        region_geojson={"name": job_in.region_name, "type": "Polygon", "coordinates": []},
        scientific_question=job_in.scientific_question,
        status="pending"
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    logger.info(f"Research Job created: {new_job.id} for user {current_user.username}")
    return {"job_id": new_job.id, "status": new_job.status}

@router.get("/jobs", response_model=List[Dict[str, Any]])
def list_research_jobs(db: Session = Depends(get_db)):
    jobs = db.query(ResearchJob).order_by(ResearchJob.created_at.desc()).all()
    return [
        {
            "id": j.id, 
            "goal": j.goal, 
            "region_name": j.region_geojson.get("name") if j.region_geojson else "Unknown", 
            "scientific_question": j.scientific_question, 
            "status": j.status, 
            "created_at": j.created_at
        } for j in jobs
    ]

@router.get("/jobs/{job_id}", response_model=Dict[str, Any])
def get_job_details(job_id: int, db: Session = Depends(get_db)):
    job = db.query(ResearchJob).filter(ResearchJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    hypotheses = db.query(Hypothesis).filter(Hypothesis.job_id == job_id).all()
    experiments = db.query(FieldExperiment).filter(FieldExperiment.job_id == job_id).all()
    simulations = db.query(SimulationLog).filter(SimulationLog.job_id == job_id).all()
    
    return {
        "id": job.id,
        "goal": job.goal,
        "scientific_question": job.scientific_question,
        "status": job.status,
        "results": job.results,
        "created_at": job.created_at,
        "hypotheses": [
            {
                "id": h.id,
                "title": h.title,
                "description": h.description,
                "domain": h.domain,
                "confidence_score": h.confidence_score,
                "supporting_evidence": h.supporting_evidence,
                "contradictory_evidence": h.contradictory_evidence,
                "assumptions": h.assumptions,
                "experiments_needed": h.experiments_needed,
                "data_gaps": h.data_gaps,
                "citations": h.citations
            } for h in hypotheses
        ],
        "experiments": [
            {
                "id": e.id,
                "hypothesis_id": e.hypothesis_id,
                "title": e.title,
                "gps_targets": e.targets_geojson,
                "equipment": e.equipment,
                "sampling_frequency": e.sampling_frequency,
                "budget_usd": e.budget_usd,
                "risk_assessment": e.risk_assessment
            } for e in experiments
        ],
        "simulations": [
            {
                "id": s.id,
                "type": s.type,
                "parameters": s.parameters,
                "output_data": s.output_data,
                "run_time_seconds": s.run_time_seconds,
                "created_at": s.created_at
            } for s in simulations
        ]
    }

@router.post("/jobs/{job_id}/start")
def start_research_job(
    job_id: int, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db),
    current_user: TokenData = Depends(RoleChecker(["scientist", "admin"]))
):
    job = db.query(ResearchJob).filter(ResearchJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status not in ["pending", "failed"]:
        raise HTTPException(status_code=400, detail=f"Job is already in state: {job.status}")
        
    orchestrator = AGIOrchestrator(db)
    background_tasks.add_task(orchestrator.execute_job, job_id)
    
    return {"message": "Job execution started in background", "job_id": job_id}

# Direct simulations endpoints
@router.post("/simulations/groundwater")
def simulate_groundwater(params: SimulationGroundwaterParams):
    engine = SimulationEngine()
    result = engine.run_groundwater_simulation(job_id=None, params=params.model_dump())
    return result

@router.post("/simulations/erosion")
def simulate_erosion(params: SimulationErosionParams):
    engine = SimulationEngine()
    result = engine.run_erosion_simulation(job_id=None, params=params.model_dump())
    return result

@router.post("/simulations/seismic")
def simulate_seismic(params: SimulationSeismicParams):
    engine = SimulationEngine()
    result = engine.run_seismic_simulation(job_id=None, params=params.model_dump())
    return result

# RAG & Literature
@router.post("/literature/index")
def index_literature(upload: LiteratureUpload, current_user: TokenData = Depends(RoleChecker(["scientist", "admin"]))):
    # Load document content into index
    neo4j_client.add_paper(title=upload.title, doi=upload.doi, authors=upload.authors, abstract=upload.content[:300])
    
    # Split upload content into chunks and index in vector db
    chunks = literature_agent._chunk_text(upload.content, chunk_size=200)
    for i, chunk in enumerate(chunks):
        vector_db.insert_chunk(
            text=chunk,
            metadata={"doi": upload.doi, "title": upload.title, "chunk_id": i}
        )
    return {"message": "Literature indexed successfully", "chunks_count": len(chunks)}

@router.get("/literature/search")
def search_literature(query: str):
    results = vector_db.similarity_search(query, top_k=5)
    return results

@router.get("/literature/graph")
def get_literature_citation_graph():
    graph = neo4j_client.get_citation_graph()
    return graph
