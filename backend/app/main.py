from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from app.core.config import settings
from app.core.database import init_db
from app.core.observability import tracer, start_metrics_server
from app.api.auth import router as auth_router
from app.api.endpoints import router as ops_router
import time
import logging

# Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("EarthScienceAGI")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Middleware to measure request execution duration (OTEL integration)
@app.middleware("http")
async def log_request_metrics(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    # Logs endpoint request time in backend stdout
    logger.info(f"Path: {request.url.path} | Duration: {duration:.4f}s | Status: {response.status_code}")
    return response

# Register routers
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(ops_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
def startup_event():
    logger.info("Starting up Earth Science AGI Application...")
    # Initialize Databases
    init_db()
    # Start Prometheus server
    start_metrics_server()

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "api_documentation": "/docs"
    }

# Instrument with OpenTelemetry
try:
    FastAPIInstrumentor.instrument_app(app, tracer_provider=tracer.server_context if hasattr(tracer, 'server_context') else None)
    logger.info("FastAPI successfully instrumented with OpenTelemetry.")
except Exception as e:
    logger.warning(f"Could not instrument FastAPI with OpenTelemetry: {e}")
