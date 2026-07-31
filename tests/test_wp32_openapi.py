import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app

def test_1_swagger_docs_available():
    """DoD: La documentación en /docs (Swagger UI) funciona correctamente."""
    with TestClient(app) as client:
        response = client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "swagger" in response.text.lower() or "swagger-ui" in response.text.lower()

def test_2_redoc_available():
    """DoD: La documentación en /redoc está disponible."""
    with TestClient(app) as client:
        response = client.get("/redoc")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "redoc" in response.text.lower()

def test_3_root_redirects_to_docs():
    """DoD: La raíz GET / redirige a /docs."""
    with TestClient(app) as client:
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307 or response.status_code == 302
        assert "/docs" in response.headers["location"]

def test_4_openapi_schema_structure():
    """DoD: El esquema OpenAPI /openapi.json contiene metadatos, tags, componentes y ejemplos completos."""
    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()

        # Verificar metadatos principales
        assert schema["info"]["title"] == "Favorita Sales Predictor API"
        assert schema["info"]["version"] == "1.0.0"
        assert "description" in schema["info"]
        assert "Favorita" in schema["info"]["description"]

        # Verificar presencia de rutas
        paths = schema["paths"]
        assert "/health" in paths
        assert "/predict" in paths
        assert "/predict/batch" in paths

        # Verificar etiquetas/tags de los endpoints
        health_tags = paths["/health"]["get"]["tags"]
        assert "🏷️ Estado y Salud" in health_tags

        predict_tags = paths["/predict"]["post"]["tags"]
        assert "🏷️ Inferencia y Predicción" in predict_tags

        # Verificar que los códigos de respuesta (200, 422, 503, 500) están documentados
        predict_responses = paths["/predict"]["post"]["responses"]
        assert "200" in predict_responses
        assert "422" in predict_responses
        assert "503" in predict_responses
        assert "500" in predict_responses

        # Verificar presencia de componentes y esquemas Pydantic
        schemas = schema["components"]["schemas"]
        assert "PredictRequest" in schemas
        assert "PredictResponse" in schemas
        assert "HealthResponse" in schemas
        assert "FeaturesUsed" in schemas
        assert "HTTPErrorDetail" in schemas

        # Verificar que PredictRequest incluye descripciones y ejemplos
        req_properties = schemas["PredictRequest"]["properties"]
        assert "description" in req_properties["date"]
        assert "description" in req_properties["store_nbr"]
        assert "description" in req_properties["family"]
        assert "description" in req_properties["onpromotion"]

        # Verificar ejemplo a nivel de schema o json_schema_extra
        assert "example" in schemas["PredictRequest"] or "examples" in req_properties["date"]
