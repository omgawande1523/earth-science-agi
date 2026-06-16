import pytest
import numpy as np
from app.agents.remote_sensing import remote_sensing_agent
from app.agents.literature import literature_agent
from app.db.vector_db import vector_db

def test_spectral_indices():
    red = np.array([[0.1, 0.2], [0.3, 0.4]])
    nir = np.array([[0.5, 0.6], [0.7, 0.8]])
    green = np.array([[0.2, 0.3], [0.4, 0.5]])
    
    ndvi, ndwi = remote_sensing_agent.compute_spectral_indices(red, nir, green)
    
    # Check shape
    assert ndvi.shape == (2, 2)
    assert ndwi.shape == (2, 2)
    
    # NDVI = (0.5 - 0.1) / (0.5 + 0.1) = 0.4 / 0.6 = 0.666
    assert ndvi[0, 0] == pytest.approx(0.666666, rel=1e-4)
    # NDWI = (0.2 - 0.5) / (0.2 + 0.5) = -0.3 / 0.7 = -0.4285
    assert ndwi[0, 0] == pytest.approx(-0.42857, rel=1e-4)

def test_equation_parsing():
    text = (
        "We solve the governing groundwater equation, which is formulated as:\n"
        "$$S \\frac{\\partial h}{\\partial t} = T \\nabla^2 h + W$$\n"
        "Here, $S$ is storage, and $T$ is transmissivity. In another section, we show \\begin{equation}A = R K LS C P\\end{equation} for soil erosion loss calculations."
    )
    
    equations = literature_agent.extract_equations(text)
    
    assert len(equations) == 4
    assert "$$S \\frac{\\partial h}{\\partial t} = T \\nabla^2 h + W$$" in equations
    assert "$S$" in equations
    assert "\\begin{equation}A = R K LS C P\\end{equation}" in equations

def test_literature_indexing():
    # Insert mock document chunk
    doc_text = "The diffusivity equation is fundamental to regional groundwater model parameters."
    vector_db.insert_chunk(doc_text, {"doi": "doi:10.1234/test_paper", "title": "Test Paper"})
    
    # Search
    res = vector_db.similarity_search("diffusivity parameter", top_k=1)
    assert len(res) > 0
    assert "diffusivity" in res[0]["text"]
    assert res[0]["metadata"]["doi"] == "doi:10.1234/test_paper"
