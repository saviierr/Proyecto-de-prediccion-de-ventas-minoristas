import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import app.api as api_module
from app.api import app
from src.features import build_features, DateOutOfRangeError, UnknownStoreError, UnknownFamilyError

VALID_PAYLOAD = {
    "date": "2017-08-16",
    "store_nbr": 44,
    "family": "GROCERY I",
    "onpromotion": 12.0
}

def test_1_health_reports_degraded_when_model_not_loaded(monkeypatch):
    """DoD: GET /health responde correctamente también en estado degradado (modelo no cargado)."""
    with TestClient(app) as client:
        monkeypatch.setattr(api_module, "model_loaded", False)
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "degraded"
        assert data["model_loaded"] is False

def test_2_predict_returns_503_when_model_not_loaded(monkeypatch):
    """DoD: POST /predict con el modelo no disponible devuelve 503, no un 500 ni un 200 fantasma."""
    with TestClient(app) as client:
        monkeypatch.setattr(api_module, "model_loaded", False)
        response = client.post("/predict", json=VALID_PAYLOAD)
        assert response.status_code == 503
        assert "detail" in response.json()

def test_3_predict_batch_returns_503_when_model_not_loaded(monkeypatch):
    """DoD: POST /predict/batch respeta el mismo contrato de disponibilidad que /predict."""
    with TestClient(app) as client:
        monkeypatch.setattr(api_module, "model_loaded", False)
        response = client.post("/predict/batch", json={"items": [VALID_PAYLOAD]})
        assert response.status_code == 503

def test_4_predict_returns_500_on_unexpected_internal_error(monkeypatch):
    """
    DoD: un fallo inesperado dentro del pipeline de predicción (no un FeatureError)
    se traduce en 500 con un mensaje genérico, sin filtrar el traceback interno.
    """
    def boom(**kwargs):
        raise ValueError("fallo interno simulado del pipeline")

    with TestClient(app) as client:
        monkeypatch.setattr(api_module, "predict_one", boom)
        response = client.post("/predict", json=VALID_PAYLOAD)
        assert response.status_code == 500
        assert "traceback" not in response.text.lower()
        assert "fallo interno simulado" not in response.text

def test_5_date_out_of_range_error_direct():
    """
    DoD: build_features levanta DateOutOfRangeError (subclase de FeatureError) fuera del
    rango C4. WP-54: DATE_MAX ya no es un tope de negocio (2100-12-31, techo técnico), así
    que la fecha de prueba debe superarlo para seguir ejercitando esta rama.
    """
    with pytest.raises(DateOutOfRangeError):
        build_features("2150-01-01", 44, "GROCERY I", 0)

def test_6_unknown_store_error_direct():
    """DoD: build_features levanta UnknownStoreError para tiendas fuera de las 20 entrenadas."""
    with pytest.raises(UnknownStoreError):
        build_features("2017-08-16", 999, "GROCERY I", 0)

def test_7_unknown_family_error_direct():
    """DoD: build_features levanta UnknownFamilyError para familias fuera de las 33 reconocidas."""
    with pytest.raises(UnknownFamilyError):
        build_features("2017-08-16", 44, "FAMILIA_INVENTADA", 0)

def test_8_app_survives_when_model_fails_to_load_at_startup(monkeypatch):
    """
    DoD: verificación de que el modelo se carga correctamente incluye el caso inverso:
    si load_model() falla durante el arranque (lifespan), la aplicación no debe
    crashear; /health debe seguir respondiendo y reportar 'degraded'.
    """
    def boom():
        raise RuntimeError("fallo simulado de carga al iniciar")

    monkeypatch.setattr(api_module, "load_model", boom)
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "degraded"
        assert data["model_loaded"] is False

def test_9_predict_batch_returns_500_on_unexpected_internal_error(monkeypatch):
    """DoD: /predict/batch traduce un fallo inesperado del pipeline en 500, igual que /predict."""
    def boom(records):
        raise ValueError("fallo interno simulado del pipeline batch")

    with TestClient(app) as client:
        monkeypatch.setattr(api_module, "predict_batch", boom)
        response = client.post("/predict/batch", json={"items": [VALID_PAYLOAD]})
        assert response.status_code == 500
