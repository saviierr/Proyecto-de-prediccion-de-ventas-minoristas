import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app

VALID_PAYLOAD = {
    "date": "2017-08-16",
    "store_nbr": 44,
    "family": "GROCERY I",
    "onpromotion": 12.0
}

def test_1_negative_onpromotion_rejected():
    """DoD: onpromotion negativo viola 'ge=0' del contrato C4 y debe devolver 422."""
    payload = {**VALID_PAYLOAD, "onpromotion": -5}
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422

@pytest.mark.parametrize("missing_field", ["date", "store_nbr", "family", "onpromotion"])
def test_2_missing_required_field(missing_field):
    """DoD: cada uno de los 4 campos requeridos por C4 es obligatorio; su ausencia devuelve 422."""
    payload = {k: v for k, v in VALID_PAYLOAD.items() if k != missing_field}
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422

def test_3_store_nbr_wrong_type():
    """DoD: store_nbr con un valor no numérico devuelve 422 (no un 500 por fallo de coerción)."""
    payload = {**VALID_PAYLOAD, "store_nbr": "tienda-abc"}
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422

def test_4_date_wrong_format():
    """DoD: una fecha que no cumple ISO-8601 (YYYY-MM-DD) devuelve 422, no un 500."""
    payload = {**VALID_PAYLOAD, "date": "16-08-2017"}
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422

def test_5_malformed_json_body():
    """DoD: un cuerpo que no es JSON válido devuelve 422, no rompe el servidor."""
    with TestClient(app) as client:
        response = client.post(
            "/predict",
            content="{esto no es json valido,,,}",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

def test_6_wrong_content_type_form_data():
    """DoD: enviar el payload como form-data en vez de JSON devuelve 422, no un 500."""
    with TestClient(app) as client:
        response = client.post("/predict", data=VALID_PAYLOAD)
        assert response.status_code == 422

def test_7_batch_exceeds_max_items():
    """DoD: /predict/batch respeta el límite de 10 ítems del contrato C4; 11 ítems -> 422."""
    payload = {"items": [VALID_PAYLOAD] * 11}
    with TestClient(app) as client:
        response = client.post("/predict/batch", json=payload)
        assert response.status_code == 422

def test_8_batch_empty_list_returns_empty_result():
    """
    Decisión documentada: PredictBatchRequest.items no define min_length, por lo tanto
    una lista vacía es válida a nivel de esquema. El comportamiento esperado y verificado
    es 200 con una lista de resultados vacía (no un error), ya que no hay nada inválido
    que rechazar. Esta prueba fija ese comportamiento como contrato de regresión.
    """
    with TestClient(app) as client:
        response = client.post("/predict/batch", json={"items": []})
        assert response.status_code == 200
        assert response.json() == []

def test_9_extra_unknown_fields_are_ignored():
    """
    Decisión documentada: PredictRequest no define 'extra=forbid' en su model_config,
    por lo que Pydantic v2 usa el comportamiento por defecto ('ignore'): campos no
    declarados se descartan silenciosamente y la predicción continúa con 200.
    """
    payload = {**VALID_PAYLOAD, "campo_inventado": "no debería importar"}
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 200

@pytest.mark.parametrize("past_date", ["2015-06-01", "2017-08-15"])
def test_10_date_at_or_before_train_cutoff_rejected(past_date):
    """
    DoD (contrato C14): una fecha igual o anterior al corte de entrenamiento del
    modelo (2017-08-15) no es un pronóstico, es reconsultar un dato ya visto en
    entrenamiento. Debe rechazarse con 422, incluso si la fecha en sí es válida
    en formato ISO-8601 y está dentro del dataset histórico.
    """
    payload = {**VALID_PAYLOAD, "date": past_date}
    with TestClient(app) as client:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422
        assert "corte de entrenamiento" in response.text
