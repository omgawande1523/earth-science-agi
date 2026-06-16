import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import Base, engine, SessionLocal
import os

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    # Setup test tables
    Base.metadata.create_all(bind=engine)
    yield
    # We keep DB clean

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_auth_registration_and_login():
    # Register new scientist
    register_payload = {
        "username": "dr_clara_test",
        "email": "clara_test@science.org",
        "password": "strongPassword123",
        "role": "scientist"
    }
    response = client.post("/api/v1/auth/register", json=register_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "scientist"
    
    # Login
    login_payload = {
        "username": "dr_clara_test",
        "password": "strongPassword123"
    }
    login_response = client.post("/api/v1/auth/token", data=login_payload)
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()

def test_create_and_run_job():
    # Get token first
    register_payload = {
        "username": "dr_wade_test",
        "email": "wade_test@science.org",
        "password": "strongPassword123",
        "role": "scientist"
    }
    reg_resp = client.post("/api/v1/auth/register", json=register_payload)
    token = reg_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create Job
    job_payload = {
        "goal": "Map landslide risk and aquifer drawdown",
        "region_name": "San Andreas Valley",
        "scientific_question": "Does fault-induced recharge partition trigger seismic slippage?"
    }
    
    create_resp = client.post("/api/v1/auth/register", json={
        "username": "scientist_job_user",
        "email": "job_user@science.org",
        "password": "strongPassword123",
        "role": "scientist"
    })
    token = create_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post("/api/v1/jobs", json=job_payload, headers=headers)
    assert response.status_code == 200
    job_data = response.json()
    assert "job_id" in job_data
    assert job_data["status"] == "pending"
    
    job_id = job_data["job_id"]
    
    # Start Job
    start_resp = client.post(f"/api/v1/jobs/{job_id}/start", headers=headers)
    assert start_resp.status_code == 200
    assert "started" in start_resp.json()["message"]
    
    # Fetch job list
    list_resp = client.get("/api/v1/jobs")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) > 0
