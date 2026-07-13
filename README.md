# Earth Science AGI - Autonomous Scientific OS

Earth Science AGI is an enterprise-grade autonomous operating system designed for Earth science research, acting as a virtual Geologist, Hydrologist, Climatologist, Geophysicist, Remote Sensing Scientist, and Simulation orchestrator.

## System Architecture

```mermaid
graph TD
    A[User Inputs] --> B[FastAPI API Gateway]
    B --> C[AGI Orchestrator]
    C --> D[Satellite Ingestion Pipeline]
    C --> E[RAG Literature Indexer]
    C --> F[Multi-Agent Debate Engine]
    F --> |Debate & Verification| G[Hypothesis Generator]
    G --> H[Simulation Engine]
    H --> |Groundwater / Erosion / Seismic| I[PostgreSQL + PostGIS / Neo4j]
    G --> J[Field Experiment Planner]
    J --> |GPS target locations| K[Next.js Interactive Dashboard]
```

## Features

1. **Multi-Agent Specialist Debate**: Employs multiple specialized agent personas (Geology, Hydrology, Climate, Geophysics) to analyze observations, debate scenarios, verify details, and quantify parameter uncertainties.
2. **Physical PDE Simulations**: Integrated, runnable 2D finite-difference groundwater flow simulation, USLE erosion calculations, and seismic velocity refraction solvers.
3. **Geospatial Processing (GIS)**: Parses Landsat/Sentinel Multi-spectral rasters (computing NDVI/NDWI indices) and generates PostGIS-compliant GeoJSON geometries.
4. **Literature Intelligence (RAG)**: Extracts mathematical formulations and indexing text chunks, building a semantic graph in Neo4j.

## Repository Layout

- `backend/`: FastAPI controller service, agent implementations, and numerical models.
- `frontend/`: Next.js 14 App Router, Leaflet dynamic maps, simulation parameter controllers, and visual debate cards.
- `k8s/`: Kubernetes ConfigMaps, PVC, Deployments, and Services.
- `docker-compose.yml`: Local multi-service orchestration of DB, Neo4j, Backend, and Frontend.

## Environment Variables

Copy the following settings into a local `.env` file under `backend/` and `frontend/`:
```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/earthscience
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
SECRET_KEY=earth-science-super-secret-key-321-abc
GEMINI_API_KEY=your_gemini_api_key_here
```

## Quick Start (Local Setup)

### 1. Launch Services via Docker Compose
Build and launch PostgreSQL, Neo4j, Backend, and Frontend in background mode:
```bash
docker-compose up --build -d
```

### 2. Verify Port Mapping
- **Frontend Panel**: `http://localhost:3000`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **Prometheus Metrics Engine**: `http://localhost:8000` (metrics port `8000` exporter)
- **Neo4j Cypher Console**: `http://localhost:7474`

### 3. Run Self-Evaluation Benchmarks
Execute the accuracy checks on physical simulations and citations formatting:
```bash
docker-compose exec backend python app/evaluation/benchmark.py
```
Or execute unit tests:
```bash
docker-compose exec backend pytest tests/
```

## Development and Contributions

### Running Backend Locally (Without Docker)
1. Initialize virtual environment:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Launch FastAPI service:
   ```bash
   uvicorn app.main:app --reload
   ```

### Running Frontend Locally (Without Docker)
1. Install node packages:
   ```bash
   cd frontend
   npm install
   ```
2. Launch dev portal:
   ```bash
   npm run dev
   ```

## Deploying on Vercel

The interactive Next.js frontend is optimized for deployment on Vercel. Because the frontend relies on simulated data logic inside the client browser, it runs independently of the backend out of the box.

To deploy it:
1. **Import the repository** into your Vercel account.
2. In the **Configure Project** step, open the **Framework Preset** dropdown and select **Next.js** (if not auto-detected).
3. Under **Root Directory**, set the path to `frontend`.
4. Click **Deploy**. Vercel will build the frontend and serve it at a public `.vercel.app` domain.

