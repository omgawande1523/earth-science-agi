from neo4j import GraphDatabase
from app.core.config import settings
import logging

logger = logging.getLogger("EarthScienceAGI")

class Neo4jClient:
    def __init__(self):
        self._driver = None
        try:
            self._driver = GraphDatabase.driver(
                settings.NEO4J_URI, 
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            logger.info("Connected to Neo4j database successfully.")
        except Exception as e:
            logger.warning(f"Could not connect to Neo4j at {settings.NEO4J_URI}: {e}. Neo4j operations will run in mock mode.")

    def close(self):
        if self._driver:
            self._driver.close()

    def add_paper(self, title: str, doi: str, authors: list[str], abstract: str):
        if not self._driver:
            logger.debug(f"[Mock Neo4j] Added paper: {title}")
            return
        
        query = """
        MERGE (p:Paper {doi: $doi})
        SET p.title = $title, p.abstract = $abstract
        WITH p
        UNWIND $authors as author_name
        MERGE (a:Author {name: author_name})
        MERGE (a)-[:AUTHORED]->(p)
        """
        with self._driver.session() as session:
            session.run(query, doi=doi, title=title, abstract=abstract, authors=authors)

    def add_citation(self, source_doi: str, target_doi: str):
        if not self._driver:
            logger.debug(f"[Mock Neo4j] Added citation: {source_doi} -> {target_doi}")
            return
        
        query = """
        MERGE (s:Paper {doi: $source_doi})
        MERGE (t:Paper {doi: $target_doi})
        MERGE (s)-[:CITES]->(t)
        """
        with self._driver.session() as session:
            session.run(query, source_doi=source_doi, target_doi=target_doi)

    def add_contradiction(self, paper_a_doi: str, paper_b_doi: str, description: str):
        if not self._driver:
            logger.debug(f"[Mock Neo4j] Contradiction between {paper_a_doi} and {paper_b_doi}: {description}")
            return
        
        query = """
        MERGE (a:Paper {doi: $paper_a_doi})
        MERGE (b:Paper {doi: $paper_b_doi})
        MERGE (a)-[r:CONTRADICTS {description: $description}]->(b)
        """
        with self._driver.session() as session:
            session.run(query, paper_a_doi=paper_a_doi, paper_b_doi=paper_b_doi, description=description)

    def get_citation_graph(self) -> list[dict]:
        if not self._driver:
            # Return placeholder graph mock nodes/edges
            return [
                {"source": "doi:10.1029/98WR02213", "target": "doi:10.1016/j.jhydrol.2005.03.011", "type": "CITES"},
                {"source": "doi:10.1016/j.jhydrol.2005.03.011", "target": "doi:10.1111/j.1752-1688.2001.tb03623.x", "type": "CITES"},
                {"source": "doi:10.1029/98WR02213", "target": "doi:10.1111/j.1752-1688.2001.tb03623.x", "type": "CONTRADICTS", "description": "Opposing views on subsurface recharge routes."}
            ]
        
        query = """
        MATCH (s:Paper)-[r]->(t:Paper)
        RETURN s.doi as source, t.doi as target, type(r) as type, r.description as description
        LIMIT 50
        """
        with self._driver.session() as session:
            result = session.run(query)
            return [record.data() for record in result]

neo4j_client = Neo4jClient()
