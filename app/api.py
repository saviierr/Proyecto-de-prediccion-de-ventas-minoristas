from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from app.schemas import (
    PredictRequest, PredictBatchRequest, PredictResponse,
    HealthResponse, FeaturesUsed, HTTPErrorDetail
)
from src.predict import load_model, predict_one, predict_batch
from src.features import FeatureError
from src.config import DIM_STORES_PATH, OIL_CALENDAR_PATH, HOLIDAYS_PATH

model_loaded = False
model_meta = {}

API_DESCRIPTION = """
# 🛒 Favorita Sales Predictor API

Servicio web de Machine Learning para anticipar la demanda y predecir ventas diarias por tienda y familia de producto en la **Corporación Favorita** (Ecuador).

---

## 📐 Arquitectura de Inferencia (Contrato C4)

Para ofrecer una experiencia óptima y baja complejidad en la integración:
1. **El usuario aporta solo 4 variables de entrada**: `date`, `store_nbr`, `family`, `onpromotion`.
2. **El backend deriva automáticamente las 13 variables contextuales restantes**:
   - Atributos de tienda (`city`, `state`, `type`, `cluster`) desde `dim_stores.parquet`.
   - Precio del petróleo WTI (`dcoilwtico`) desde `oil_calendar.parquet`.
   - Resolución de feriados y eventos especiales (`is_holiday`, `is_event`) filtrados por jerarquía geográfica (Nacional, Regional, Local) y días laborables desde `holidays_resolved.parquet`.
   - Desglose temporal (`year`, `month`, `quarter`, `day_of_week`, `day_of_year`, `is_weekend`, `week_of_month`).

---

## 👥 Equipo e Institución
- **Institución:** Universidad Internacional del Ecuador (UIDE)
- **Integrantes:** Marlon Savier Torres Soto · Anderson Michael Calva Vivanco
- **Modelo:** LightGBM Regressor (`log1p(sales)`) | **Métricas:** RMSE 293.36 / MAE 88.06 / R² 0.9568
"""

tags_metadata = [
    {
        "name": "🏷️ Estado y Salud",
        "description": "Endpoints para monitorear el estado del servicio, verificar si el modelo `.joblib` está cargado y comprobar las tablas de referencia.",
    },
    {
        "name": "🏷️ Inferencia y Predicción",
        "description": "Endpoints para estimar las ventas diarias en unidades físicas de productos por tienda (individual o en lote).",
    },
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model_loaded, model_meta
    try:
        model_data = load_model()
        model_loaded = True
        model_meta = {
            "version": model_data.get("version", "1.0.0"),
            "algorithm": model_data.get("algorithm", "LightGBM (LGBMRegressor)"),
            "trained_at": model_data.get("trained_at", "Unknown"),
            "n_features": len(model_data.get("feature_cols", []))
        }
    except Exception as e:
        model_loaded = False
        print(f"Error cargando modelo al inicio: {e}")
    
    yield

app = FastAPI(
    title="Favorita Sales Predictor API",
    version="1.0.0",
    description=API_DESCRIPTION,
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

@app.exception_handler(FeatureError)
async def feature_error_handler(request: Request, exc: FeatureError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})

@app.get("/", include_in_schema=False)
def root():
    """Redirige automáticamente la raíz hacia la documentación Swagger UI."""
    return RedirectResponse(url="/docs")

@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["🏷️ Estado y Salud"],
    summary="Estado de salud de la API y disponibilidad del modelo",
    responses={
        200: {
            "description": "API operativa y modelo listo para recibir inferencias.",
            "model": HealthResponse
        },
        503: {
            "description": "Servicio degradado o modelo no disponible.",
            "model": HTTPErrorDetail
        }
    }
)
def health():
    """
    Verifica el estado de operación de la API:
    - Estado de carga del modelo en memoria (`model_loaded`).
    - Metadatos del algoritmo y versión.
    - Estado de presencia física de los 3 archivos Parquet de referencia (`dim_stores`, `oil_calendar`, `holidays_resolved`).
    """
    tables = {
        "dim_stores": DIM_STORES_PATH.exists(),
        "oil_calendar": OIL_CALENDAR_PATH.exists(),
        "holidays_resolved": HOLIDAYS_PATH.exists()
    }
    
    status = "ok" if model_loaded and all(tables.values()) else "degraded"
    
    return HealthResponse(
        status=status,
        model_loaded=model_loaded,
        model_version=model_meta.get("version"),
        algorithm=model_meta.get("algorithm"),
        trained_at=model_meta.get("trained_at"),
        n_features=model_meta.get("n_features"),
        reference_tables=tables
    )

@app.post(
    "/predict",
    response_model=PredictResponse,
    tags=["🏷️ Inferencia y Predicción"],
    summary="Predecir ventas para una tienda, fecha y familia de producto",
    responses={
        200: {
            "description": "Predicción calculada exitosamente con resumen de características derivadas.",
            "model": PredictResponse
        },
        422: {
            "description": "Error de validación en la solicitud (tienda no entrenada, familia desconocida o fecha fuera de rango).",
            "model": HTTPErrorDetail
        },
        503: {
            "description": "El modelo de predicción no se encuentra disponible.",
            "model": HTTPErrorDetail
        },
        500: {
            "description": "Error interno del servidor durante la ejecución del Pipeline de predicción.",
            "model": HTTPErrorDetail
        }
    }
)
def predict(request: PredictRequest):
    """
    Realiza una predicción individual de ventas en unidades físicas.

    **Entradas requeridas del usuario:**
    - `date`: Fecha de predicción (Rango: 2013-01-01 a 2017-12-26).
    - `store_nbr`: Identificador de la tienda (Una de las 20 tiendas entrenadas).
    - `family`: Categoría del producto (Una de las 33 familias reconocidas).
    - `onpromotion`: Cantidad de productos en promoción.

    **Salida:**
    - `prediction`: Estimación de ventas diarias en unidades físicas.
    - `features_used`: Desglose transparente de las 13 características derivadas internamente por el backend.
    """
    if not model_loaded:
        raise HTTPException(status_code=503, detail="El modelo no está disponible.")
        
    try:
        result = predict_one(
            date_str=request.date.isoformat(),
            store_nbr=request.store_nbr,
            family=request.family,
            onpromotion=request.onpromotion
        )
        
        return PredictResponse(
            prediction=result["prediction"],
            model_version=model_meta.get("version", "1.0.0"),
            features_used=FeaturesUsed(**result["features_used"])
        )
    except FeatureError as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error interno en predicción.")

@app.post(
    "/predict/batch",
    response_model=list[PredictResponse],
    tags=["🏷️ Inferencia y Predicción"],
    summary="Predecir ventas en lote (múltiples registros a la vez)",
    responses={
        200: {
            "description": "Lista de predicciones calculadas exitosamente.",
            "model": list[PredictResponse]
        },
        422: {
            "description": "Error de validación en uno o más registros del lote.",
            "model": HTTPErrorDetail
        },
        503: {
            "description": "El modelo de predicción no se encuentra disponible.",
            "model": HTTPErrorDetail
        },
        500: {
            "description": "Error interno del servidor durante la ejecución en lote.",
            "model": HTTPErrorDetail
        }
    }
)
def predict_batch_endpoint(request: PredictBatchRequest):
    """
    Realiza predicciones en lote (máximo 10 ítems por solicitud).
    Ideal para escenarios donde se requiere comparar estimaciones entre tiendas o familias simultáneamente.
    """
    if not model_loaded:
        raise HTTPException(status_code=503, detail="El modelo no está disponible.")
        
    try:
        records = [
            {
                "date": item.date.isoformat(),
                "store_nbr": item.store_nbr,
                "family": item.family,
                "onpromotion": item.onpromotion
            }
            for item in request.items
        ]
        results = predict_batch(records)
        return [
            PredictResponse(
                prediction=r["prediction"],
                model_version=model_meta.get("version", "1.0.0"),
                features_used=FeaturesUsed(**r["features_used"])
            )
            for r in results
        ]
    except FeatureError as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno en predicción batch: {str(e)}")
