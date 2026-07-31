import sys
import os
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app
from app.schemas import PredictResponse

VALID_PAYLOAD = {
    "date": "2017-08-16",
    "store_nbr": 44,
    "family": "GROCERY I",
    "onpromotion": 12.0
}

def test_1_unknown_route_returns_404():
    """DoD: una ruta que no existe en la API devuelve 404, no un error genérico."""
    with TestClient(app) as client:
        response = client.get("/ruta-que-no-existe")
        assert response.status_code == 404

def test_2_get_on_predict_returns_405():
    """DoD: /predict solo acepta POST; un GET debe devolver 405 (método no permitido)."""
    with TestClient(app) as client:
        response = client.get("/predict")
        assert response.status_code == 405

def test_3_delete_on_health_returns_405():
    """DoD: /health solo acepta GET; un DELETE debe devolver 405."""
    with TestClient(app) as client:
        response = client.delete("/health")
        assert response.status_code == 405

def test_4_predict_response_content_type_is_json():
    """DoD: toda respuesta 200 de /predict declara Content-Type application/json."""
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID_PAYLOAD)
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("application/json")

def test_5_predict_batch_response_content_type_is_json():
    """DoD: toda respuesta 200 de /predict/batch declara Content-Type application/json."""
    with TestClient(app) as client:
        response = client.post("/predict/batch", json={"items": [VALID_PAYLOAD]})
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("application/json")

def test_6_predict_response_matches_full_schema():
    """
    DoD: la respuesta de /predict, deserializada estrictamente contra el modelo
    Pydantic PredictResponse (contrato C4), no pierde ni agrega campos inesperados.
    """
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID_PAYLOAD)
        assert response.status_code == 200
        parsed = PredictResponse.model_validate(response.json())
        assert parsed.prediction >= 0
        assert parsed.unit == "unidades"
        assert parsed.features_used.city == "Quito"
        assert isinstance(parsed.features_used.dcoilwtico, float)
        assert isinstance(parsed.features_used.oil_is_fallback, bool)

def test_7_validation_error_response_has_detail_field():
    """DoD: los errores 422 exponen un cuerpo JSON parseable con información del error."""
    with TestClient(app) as client:
        response = client.post("/predict", json={**VALID_PAYLOAD, "store_nbr": 999})
        assert response.status_code == 422
        body = response.json()
        assert "detail" in body
