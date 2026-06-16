import numpy as np
from typing import Dict, List, Any
import logging

logger = logging.getLogger("EarthScienceAGI")

class FieldExperimentPlannerAgent:
    def __init__(self):
        pass

    def design_experiment(
        self, 
        job_id: int, 
        hypothesis: Dict[str, Any], 
        bounds: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Calculates optimal spatial field survey coordinates and lists equipment, frequency, budget, and risks.
        """
        logger.info(f"Designing experiment for hypothesis: {hypothesis['title']}")
        
        # Calculate coordinate targets inside the bounding box
        west = bounds.get("west", -122.0)
        east = bounds.get("east", -121.9)
        south = bounds.get("south", 37.0)
        north = bounds.get("north", 37.1)
        
        # Generate 3 spatial points inside bounds (center, northwest, southeast)
        gps_targets = [
            {"name": "Core drilling location Alpha", "latitude": float((south + north) / 2.0), "longitude": float((west + east) / 2.0)},
            {"name": "Resistivity line endpoint Beta", "latitude": float(north - 0.02), "longitude": float(west + 0.02)},
            {"name": "Piezometer test well Gamma", "latitude": float(south + 0.02), "longitude": float(east - 0.02)}
        ]
        
        # Equipment and budget based on domain
        domain = hypothesis.get("domain", "General")
        if "Hydrology" in domain:
            equipment = ["Solinst Piezometers", "Dye Tracer (Rhodamine WT)", "Levelogger Edge Water Level Logger", "YSI Multi-parameter Water Quality Meter"]
            budget = 14500.0
            sampling_frequency = "Hourly automated loggers + Weekly grab sampling"
            risks = [
                {"hazard": "Tracer dilution", "probability": "Medium", "impact": "High", "mitigation": "Increase dye concentration based on flow measurements"},
                {"hazard": "Piezometer clogging", "probability": "Low", "impact": "Medium", "mitigation": "Equip with sand screens and flush monthly"}
            ]
        elif "Soil" in domain or "Erosion" in domain or "Climatology" in domain:
            equipment = ["TDR Soil Moisture Probe", "Datalogger CR1000X", "Rain Gauge (Tipping Bucket)", "Core Soil Sampler"]
            budget = 6800.0
            sampling_frequency = "Daily logs + Event-based runoff measurement"
            risks = [
                {"hazard": "Equipment exposure to extreme heat", "probability": "High", "impact": "Low", "mitigation": "Install heat shields and solar ventilation"}
            ]
        else:
            equipment = ["GPS Rover System", "Inclinometers", "Handheld Shear Vanes"]
            budget = 4000.0
            sampling_frequency = "Monthly manual reading"
            risks = [
                {"hazard": "Access permits delays", "probability": "Medium", "impact": "High", "mitigation": "Submit requests to regional land management 6 weeks prior"}
            ]
            
        design = {
            "title": f"Validation Survey: {hypothesis['title']}",
            "gps_targets": gps_targets,
            "equipment_list": equipment,
            "sampling_frequency": sampling_frequency,
            "budget_usd": budget,
            "risk_assessment": risks
        }
        
        return design

experiment_planner = FieldExperimentPlannerAgent()
