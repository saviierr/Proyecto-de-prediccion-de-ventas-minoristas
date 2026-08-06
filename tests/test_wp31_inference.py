import sys
import os
import pytest
import pandas as pd
from datetime import date
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app
from src.features import build_features
from src.config import DIM_STORES_PATH, PROCESSED_DIR, FEATURE_COLS

VALID_PARQUET_PATH = PROCESSED_DIR / "valid.parquet"

def test_1_health_and_model_loaded():
    """DoD: Verificar que la API arranca y el modelo/referencias están cargados."""
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["model_loaded"] is True
        assert data["n_features"] == 17
        assert data["reference_tables"]["dim_stores"] is True
        assert data["reference_tables"]["oil_calendar"] is True
        assert data["reference_tables"]["holidays_resolved"] is True

def test_2_predict_single_item():
    """DoD: Endpoint POST /predict funcional que completa variables y devuelve predicción JSON."""
    payload = {
        "date": "2017-08-16",
        "store_nbr": 44,
        "family": "GROCERY I",
        "onpromotion": 12.0
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "prediction" in data
        assert isinstance(data["prediction"], float)
        assert data["prediction"] >= 0
        assert data["unit"] == "unidades"
        assert data["model_version"] == "1.0.0"
        
        # Verificar que el backend derivó las features correctamente
        fu = data["features_used"]
        assert fu["city"] == "Quito"
        assert fu["state"] == "Pichincha"
        assert fu["type"] == "A"
        assert fu["cluster"] == 5
        assert isinstance(fu["dcoilwtico"], float)
        assert fu["is_holiday"] in (0, 1)
        assert fu["is_event"] in (0, 1)

def test_3_predict_batch():
    """DoD: Endpoint POST /predict/batch funcional para múltiples ítems."""
    payload = {
        "items": [
            {"date": "2017-08-16", "store_nbr": 44, "family": "GROCERY I", "onpromotion": 12.0},
            {"date": "2017-08-16", "store_nbr": 1, "family": "BEVERAGES", "onpromotion": 0.0}
        ]
    }
    with TestClient(app) as client:
        response = client.post("/predict/batch", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["features_used"]["city"] == "Quito"
        assert data[1]["features_used"]["city"] == "Quito"

def test_4_invalid_family_error_422():
    """DoD: Validación de familia no reconocida devuelve HTTP 422 en español."""
    payload = {
        "date": "2017-08-16",
        "store_nbr": 44,
        "family": "FAMILIA_INVENTADA",
        "onpromotion": 0
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        assert "no reconocida" in response.text or "Familias válidas" in response.text

def test_5_invalid_store_error_422():
    """DoD: Validación de tienda no entrenada devuelve HTTP 422."""
    payload = {
        "date": "2017-08-16",
        "store_nbr": 999,
        "family": "GROCERY I",
        "onpromotion": 0
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        assert "no entrenada" in response.text

def test_6_invalid_date_error_422():
    """
    DoD: Validación de fecha fuera de rango devuelve HTTP 422. WP-54: 2030-01-01 ya es una
    fecha futura válida (sin tope de negocio); se usa una fecha más allá del techo técnico
    de seguridad (2100-12-31).
    """
    payload = {
        "date": "2150-01-01",
        "store_nbr": 44,
        "family": "GROCERY I",
        "onpromotion": 0
    }
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        assert "fuera de rango" in response.text

def test_7_feature_parity_against_valid_parquet():
    """
    DoD / Paridad: Verificar que las 17 features derivadas por build_features()
    coinciden exactamente con las filas correspondientes de valid.parquet.
    """
    if not VALID_PARQUET_PATH.exists():
        pytest.skip("data/processed/valid.parquet no existe")
        
    v = pd.read_parquet(VALID_PARQUET_PATH)
    
    # Probar 5 casos representativos
    test_cases = [
        (date(2017, 7, 24), 32, "AUTOMOTIVE"),
        (date(2017, 7, 24), 1, "GROCERY I"),
        (date(2017, 7, 16), 44, "GROCERY I"),
        (date(2017, 8, 10), 44, "BEVERAGES"),
        (date(2017, 7, 20), 25, "PRODUCE"),
    ]
    
    for d, store, family in test_cases:
        vrow = v[(v["date"] == d) & (v["store_nbr"] == store) & (v["family"] == family)]
        if vrow.empty:
            continue
        vrow = vrow.iloc[0]
        
        df_derived = build_features(d.isoformat(), store, family, float(vrow["onpromotion"]))
        assert len(df_derived.columns) == 17
        
        row_derived = df_derived.iloc[0]
        for col in FEATURE_COLS:
            actual = row_derived[col]
            expected = vrow[col]
            if isinstance(actual, float):
                assert abs(actual - expected) < 1e-4, f"Diferencia en {col}: {actual} vs {expected}"
            else:
                assert actual == expected, f"Diferencia en {col}: {actual} vs {expected}"
