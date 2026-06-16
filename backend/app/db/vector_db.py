import numpy as np
from typing import List, Dict, Any
import logging

logger = logging.getLogger("EarthScienceAGI")

class VectorDBClient:
    def __init__(self):
        # We build a robust memory-backed index as a default fallback,
        # ensuring the application can query/index literature immediately.
        # In full production, this would sync with pgvector or Qdrant/Milvus.
        self.nodes: List[Dict[str, Any]] = []
        self.vectors: List[np.ndarray] = []
        self._seed_mock_data()

    def _seed_mock_data(self):
        # Seed standard Earth Science reference document chunks
        seed_texts = [
            ("Groundwater recharge is highly dependent on subsurface joint networks and fracture sets.", {"doi": "doi:10.1029/98WR02213", "section": "Introduction"}),
            ("SAR (Synthetic Aperture Radar) backscatter indices identify shallow subsurface hydrological pathways.", {"doi": "doi:10.1016/j.jhydrol.2005.03.011", "section": "Methodology"}),
            ("Erosion rate estimates are computed using the Universal Soil Loss Equation (USLE) taking A = R * K * LS * C * P.", {"doi": "doi:10.1111/j.1752-1688.2001.tb03623.x", "section": "Discussion"}),
            ("Seismic ray travel time equations follow t = integral(1/v ds) along the geodesic path.", {"doi": "doi:10.1093/gji/ggy032", "section": "Theory"})
        ]
        for text, meta in seed_texts:
            self.insert_chunk(text, meta)

    def _get_embedding(self, text: str) -> np.ndarray:
        # Generate a deterministic pseudo-embedding vector for robustness
        # In a real environment, this utilizes Gemini/OpenAI embeddings or HuggingFace SentenceTransformers
        h = hash(text)
        np.random.seed(abs(h) % (2**32 - 1))
        vec = np.random.randn(128)
        norm = np.linalg.norm(vec)
        return vec / norm if norm > 0 else vec

    def insert_chunk(self, text: str, metadata: Dict[str, Any]):
        vector = self._get_embedding(text)
        self.nodes.append({
            "text": text,
            "metadata": metadata
        })
        self.vectors.append(vector)
        logger.info(f"Chunk indexed: '{text[:40]}...' with metadata {metadata}")

    def similarity_search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if not self.vectors:
            return []
        
        query_vector = self._get_embedding(query)
        query_words = set(query.lower().replace(",", " ").replace(".", " ").split())
        similarities = []
        for i, vec in enumerate(self.vectors):
            sim = np.dot(query_vector, vec)  # Cosine similarity since vectors are normalized
            # Word overlap boost
            chunk_text = self.nodes[i]["text"].lower()
            overlap = sum(1 for w in query_words if w in chunk_text and len(w) > 3)
            sim += overlap * 1.5
            similarities.append(sim)
            
        top_indices = np.argsort(similarities)[::-1][:top_k]
        results = []
        for idx in top_indices:
            results.append({
                "text": self.nodes[idx]["text"],
                "metadata": self.nodes[idx]["metadata"],
                "score": float(similarities[idx])
            })
        return results

vector_db = VectorDBClient()
