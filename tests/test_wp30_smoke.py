import sys
import os
# pyrefly: ignore [missing-import]
import pytest
# pyrefly: ignore [missing-import]
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app
from src.features import build_features
from src.config import DIM_STORES_PATH

client = TestClient(app)

def test_1_app_starts():
    assert app is not None

def test_2_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["model_loaded"] is True
        assert data["n_features"] == 17

def test_3_predict_success():
    payload = {
        "date": "2017-08-16",
        "store_nbr": 44,
        "family": "GROCERY I",
        "onpromotion": 12
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["prediction"] >= 0
        assert data["features_used"]["city"] == "Quito"
    
def test_4_predict_invalid_store():
    payload = {
        "date": "2017-08-16",
        "store_nbr": 99,
        "family": "GROCERY I",
        "onpromotion": 0
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        assert "no entrenada" in response.text

def test_5_predict_invalid_date():
    payload = {
        "date": "2026-01-01",
        "store_nbr": 44,
        "family": "GROCERY I",
        "onpromotion": 0
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        assert "fuera de rango" in response.text

def test_6_parity_features():
    if not DIM_STORES_PATH.exists():
        pytest.skip("Datos de referencia no disponibles")
        
    df = build_features("2017-08-16", 44, "GROCERY I", 12.0)
    
    assert len(df.columns) == 17
    row = df.iloc[0]
    assert row["store_nbr"] == 44
    assert row["family"] == "GROCERY I"
    assert row["city"] == "Quito"
    assert row["state"] == "Pichincha"
    assert row["year"] == 2017
    assert row["month"] == 8
