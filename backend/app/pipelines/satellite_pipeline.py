import os
import time
from app.agents.remote_sensing import remote_sensing_agent
import logging

logger = logging.getLogger("EarthScienceAGI")

class SatelliteIngestionPipeline:
    def __init__(self, storage_dir: str = "D:/EarthScienceAGI/storage/satellite"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)

    def trigger_ingestion(self, job_id: int, region_name: str) -> str:
        """
        Triggers mock downloading and cropping of Landsat 8 and Sentinel 2 imagery
        for a given region. Returns filepath of the compiled TIFF file.
        """
        logger.info(f"Triggering satellite ingestion pipeline for job={job_id}, region={region_name}")
        
        # Simulate network latency
        time.sleep(0.5)
        
        file_name = f"job_{job_id}_{region_name.lower().replace(' ', '_')}_composite.tif"
        output_path = os.path.join(self.storage_dir, file_name)
        
        # Write mock multi-band TIFF
        remote_sensing_agent.create_mock_geotiff(output_path)
        logger.info(f"Geospatial composite TIFF compiled at: {output_path}")
        return output_path

satellite_pipeline = SatelliteIngestionPipeline()
