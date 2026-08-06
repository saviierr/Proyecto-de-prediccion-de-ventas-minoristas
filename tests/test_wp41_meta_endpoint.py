import sys
import os
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app
from src.config import (
    TRAINED_STORES, TRAINED_FAMILIES, FORECAST_ORIGIN, FORECAST_HORIZON_EXTENDED,
    DATE_MIN, TRAIN_CUTOFF_DATE,
)

def test_1_meta_returns_200_with_full_shape():
    """DoD: GET /meta responde 200 con el shape completo del contrato C11."""
    with TestClient(app) as client:
        response = client.get("/meta")
        assert response.status_code == 200
        data = response.json()
        assert "trained_stores" in data
        assert "trained_families" in data
        assert "date_min" in data
        assert "date_max" in data

def test_2_trained_stores_match_config_exactly():
    """DoD: trained_stores tiene exactamente las 20 tiendas de TRAINED_STORES, sin inventar ni omitir."""
    with TestClient(app) as client:
        data = client.get("/meta").json()
        returned_stores = [s["store_nbr"] for s in data["trained_stores"]]
        assert sorted(returned_stores) == sorted(TRAINED_STORES)
        assert len(data["trained_stores"]) == 20

def test_3_each_store_has_city_and_state():
    """DoD: cada tienda trae ciudad y provincia (para que el frontend no muestre solo un número)."""
    with TestClient(app) as client:
        data = client.get("/meta").json()
        for store in data["trained_stores"]:
            assert isinstance(store["city"], str) and store["city"]
            assert isinstance(store["state"], str) and store["state"]

def test_4_trained_families_match_config_exactly():
    """DoD: trained_families coincide exactamente con TRAINED_FAMILIES (33 familias)."""
    with TestClient(app) as client:
        data = client.get("/meta").json()
        assert sorted(data["trained_families"]) == sorted(TRAINED_FAMILIES)

def test_5_date_range_matches_config():
    """DoD: date_min y date_max reflejan el rango de pronóstico a futuro (contrato C14)."""
    with TestClient(app) as client:
        data = client.get("/meta").json()
        assert data["date_min"] == FORECAST_ORIGIN
        assert data["date_max"] == FORECAST_HORIZON_EXTENDED

def test_7_training_period_is_informational_not_a_forecast_limit():
    """
    DoD (WP-54): training_data_start/end reflejan el período de entrenamiento real
    (contexto para el usuario), y son distintos de date_min/date_max — no deben
    usarse para limitar qué fechas se pueden pronosticar.
    """
    with TestClient(app) as client:
        data = client.get("/meta").json()
        assert data["training_data_start"] == DATE_MIN
        assert data["training_data_end"] == TRAIN_CUTOFF_DATE
        assert data["training_data_end"] != data["date_max"]

def test_6_meta_documented_in_openapi_schema():
    """DoD: /meta aparece documentado en /openapi.json, igual que el resto de endpoints."""
    with TestClient(app) as client:
        schema = client.get("/openapi.json").json()
        assert "/meta" in schema["paths"]
        assert "MetaResponse" in schema["components"]["schemas"]
