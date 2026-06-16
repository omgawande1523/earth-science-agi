from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from prometheus_client import Counter, Histogram, start_http_server
from app.core.config import settings
import logging

# Log configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("EarthScienceAGI")

# OpenTelemetry Setup
def setup_tracing(service_name: str = "earth-science-agi-backend") -> trace.Tracer:
    resource = Resource.create(attributes={"service.name": service_name})
    provider = TracerProvider(resource=resource)
    
    try:
        otlp_exporter = OTLPSpanExporter(endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT, insecure=True)
        processor = BatchSpanProcessor(otlp_exporter)
        provider.add_span_processor(processor)
        logger.info(f"OpenTelemetry configured successfully, exporting to {settings.OTEL_EXPORTER_OTLP_ENDPOINT}")
    except Exception as e:
        logger.warning(f"Could not connect to OTLP collector: {e}. Falling back to default provider.")
        
    trace.set_tracer_provider(provider)
    return trace.get_tracer(service_name)

tracer = setup_tracing()

# Custom Prometheus Metrics
SIMULATION_RUNS = Counter(
    "earth_science_simulation_runs_total",
    "Total number of simulations executed",
    ["simulation_type"]
)

SIMULATION_DURATION = Histogram(
    "earth_science_simulation_duration_seconds",
    "Time spent running simulations in seconds",
    ["simulation_type"]
)

AGENT_DEBATE_STEPS = Counter(
    "earth_science_agent_debate_steps_total",
    "Total agent messages exchanged in structured debates",
    ["agent_type"]
)

HYPOTHESIS_GENERATED = Counter(
    "earth_science_hypotheses_generated_total",
    "Total hypotheses autonomously formulated by the system",
    ["domain"]
)

LITERATURE_PARSED = Counter(
    "earth_science_literature_parsed_total",
    "Total science literature documents indexed"
)

def start_metrics_server():
    try:
        start_http_server(settings.PROMETHEUS_METRICS_PORT)
        logger.info(f"Prometheus metrics server started on port {settings.PROMETHEUS_METRICS_PORT}")
    except Exception as e:
        logger.warning(f"Could not start metrics server: {e}")
