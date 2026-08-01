import sys
import os
import pandas as pd
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app
from src.config import HISTORICAL_AVG_PATH, HISTORICAL_AVG_DOW_PATH, TRAINED_STORES, TRAINED_FAMILIES

def test_1_history_ok_full_shape():
    """DoD: GET /history responde 200 con el shape completo del contrato C13 para una combinación entrenada."""
    with TestClient(app) as client:
        response = client.get("/history", params={"store_nbr": 1, "family": "GROCERY I"})
        assert response.status_code == 200
        data = response.json()
        assert data["store_nbr"] == 1
        assert data["family"] == "GROCERY I"
        assert data["avg_sales"] > 0
        assert data["median_sales"] > 0
        assert data["n_obs"] > 0
        assert len(data["by_day_of_week"]) == 7

def test_2_by_day_of_week_covers_1_to_7():
    """DoD: el perfil semanal trae exactamente los 7 días (1=domingo ... 7=sábado), sin huecos ni duplicados."""
    with TestClient(app) as client:
        data = client.get("/history", params={"store_nbr": 44, "family": "BEVERAGES"}).json()
        days = sorted(p["day_of_week"] for p in data["by_day_of_week"])
        assert days == [1, 2, 3, 4, 5, 6, 7]

def test_3_unknown_combination_returns_404_in_spanish():
    """DoD: una combinación sin histórico devuelve 404 con detail en español (patrón HU-04), no un 500."""
    with TestClient(app) as client:
        response = client.get("/history", params={"store_nbr": 999, "family": "FAMILIA_INVENTADA"})
        assert response.status_code == 404
        assert "histórico" in response.json()["detail"].lower()

def test_4_missing_query_params_returns_422():
    """DoD: store_nbr/family son obligatorios; omitirlos devuelve 422, no un 500."""
    with TestClient(app) as client:
        response = client.get("/history", params={"store_nbr": 1})
        assert response.status_code == 422

def test_5_values_match_direct_pandas_aggregation():
    """
    DoD: el endpoint no inventa nada — sus valores coinciden exactamente con
    una agregación directa sobre las tablas de referencia reales (C12).
    """
    avg_df = pd.read_parquet(HISTORICAL_AVG_PATH)
    row = avg_df[(avg_df["store_nbr"] == 44) & (avg_df["family"] == "GROCERY I")].iloc[0]

    with TestClient(app) as client:
        data = client.get("/history", params={"store_nbr": 44, "family": "GROCERY I"}).json()
        assert abs(data["avg_sales"] - float(row["avg_sales"])) < 1e-2
        assert abs(data["median_sales"] - float(row["median_sales"])) < 1e-2
        assert data["n_obs"] == int(row["n_obs"])

def test_6_all_trained_combinations_have_history():
    """
    DoD: no hay un solo 404 sorpresa para el usuario dentro de lo entrenado —
    las 660 combinaciones tienda×familia entrenadas tienen histórico real.
    """
    avg_df = pd.read_parquet(HISTORICAL_AVG_PATH)
    covered = set(zip(avg_df["store_nbr"], avg_df["family"]))
    expected = {(s, f) for s in TRAINED_STORES for f in TRAINED_FAMILIES}
    assert expected.issubset(covered)

def test_7_history_documented_in_openapi_schema():
    """DoD: /history aparece documentado en /openapi.json con sus respuestas 200 y 404."""
    with TestClient(app) as client:
        schema = client.get("/openapi.json").json()
        assert "/history" in schema["paths"]
        responses = schema["paths"]["/history"]["get"]["responses"]
        assert "200" in responses
        assert "404" in responses
        assert "HistoryResponse" in schema["components"]["schemas"]
