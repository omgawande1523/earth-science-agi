from typing import List, Dict, Any
from app.core.observability import AGENT_DEBATE_STEPS
import logging

logger = logging.getLogger("EarthScienceAGI")

class SpecialistAgent:
    def __init__(self, name: str, domain: str, system_prompt: str):
        self.name = name
        self.domain = domain
        self.system_prompt = system_prompt

    def analyze(self, problem: str, context: str, debate_history: List[Dict[str, str]] = None) -> str:
        # Increment metric
        AGENT_DEBATE_STEPS.labels(agent_type=self.name.lower().replace(" ", "_")).inc()
        
        # Format debate context
        history_str = ""
        if debate_history:
            history_str = "\n".join([f"{msg['agent']}: {msg['argument']}" for msg in debate_history])
            
        # Simulating analytical reasoning output
        # In full production, this formats prompts and executes LLM calls (Gemini/GPT-4)
        if self.domain == "Geology":
            analysis = (
                f"[Geology Perspective] Structural maps indicate a regional strike-slip fault. "
                f"Lithology comprises fractured dolomite over low-permeability shale. "
                f"The alignment of joint sets matches recharge trends. "
                f"Citations support high hydraulic conductivity along fault zones (doi:10.1029/98WR02213)."
            )
        elif self.domain == "Hydrology":
            analysis = (
                f"[Hydrology Perspective] Remote sensing shows a sharp NDVI drop. "
                f"Groundwater simulations confirm a head reduction of 12m near the well field. "
                f"Recharge coefficient must be lower than estimated due to soil crusting. "
                f"Evidence: NDWI shows surface runoff increase without aquifer recharge (doi:10.1016/j.jhydrol.2005.03.011)."
            )
        elif self.domain == "Climate":
            analysis = (
                f"[Climate Perspective] Precipitation records show an 18% multi-decadal decrease. "
                f"Temperature spikes have accelerated potential evapotranspiration (PET) by 25%. "
                f"Drought severity index is at historic levels, amplifying groundwater depletion."
            )
        elif self.domain == "Geophysics":
            analysis = (
                f"[Geophysics Perspective] Seismic ray-tracing reveals a travel time delay. "
                f"Velocity models indicate a low-velocity zone at 35m depth, "
                f"consistent with a saturated unconsolidated gravel aquifer below the dolomite clay cap."
            )
        elif self.domain == "Skeptic":
            analysis = (
                f"[Verifier/Skeptic Perspective] Challenging the Hydrology claim: a 12m drawdown "
                f"requires an extraction rate of 0.08 m3/s, but current pumping reports indicate only 0.04 m3/s. "
                f"Could a secondary unmapped extraction or subsurface leakage across the fault be active?"
            )
        elif self.domain == "Uncertainty":
            analysis = (
                f"[Uncertainty Analysis] Parameter bounds: Transmissivity is bounded between "
                f"0.01 and 0.08 m^2/s. Initial head uncertainty is +/- 2.5m. "
                f"Confidence interval of the modeled drawdown is 68%, needing additional observation points."
            )
        else:
            analysis = f"[{self.name} Analysis] Observing conditions and cross-referencing available RAG literature."
            
        return analysis

class ScientificDebateEngine:
    def __init__(self):
        self.specialists = [
            SpecialistAgent("Dr. Clara Stone (Geology)", "Geology", "You are an expert structural geologist."),
            SpecialistAgent("Dr. Wade Brooks (Hydrology)", "Hydrology", "You are a senior hydrogeologist."),
            SpecialistAgent("Dr. Fiona Temp (Climate)", "Climate", "You are a climatologist examining regional trends."),
            SpecialistAgent("Dr. Marcus Wave (Geophysics)", "Geophysics", "You are a geophysicist examining seismic and resistivity surveys."),
        ]
        self.skeptic = SpecialistAgent("Dr. Veritas (Skeptic)", "Skeptic", "You challenge every scientific claim with data limits.")
        self.uncertainty = SpecialistAgent("Dr. Sigma (Uncertainty)", "Uncertainty", "You calculate standard errors and parameter confidence bounds.")

    def execute_debate(self, scientific_question: str, context: str, rounds: int = 2) -> List[Dict[str, str]]:
        debate_history: List[Dict[str, str]] = []
        
        for r in range(rounds):
            logger.info(f"Starting debate round {r+1}")
            # Each specialist adds analysis
            for agent in self.specialists:
                argument = agent.analyze(scientific_question, context, debate_history)
                debate_history.append({
                    "round": r + 1,
                    "agent": agent.name,
                    "domain": agent.domain,
                    "argument": argument
                })
                
            # Skeptic reviews and critiques the debate history
            skeptic_argument = self.skeptic.analyze(scientific_question, context, debate_history)
            debate_history.append({
                "round": r + 1,
                "agent": self.skeptic.name,
                "domain": self.skeptic.domain,
                "argument": skeptic_argument
            })
            
            # Uncertainty agent assesses the parameter margins
            uncertainty_argument = self.uncertainty.analyze(scientific_question, context, debate_history)
            debate_history.append({
                "round": r + 1,
                "agent": self.uncertainty.name,
                "domain": self.uncertainty.domain,
                "argument": uncertainty_argument
            })
            
        return debate_history

debate_engine = ScientificDebateEngine()
