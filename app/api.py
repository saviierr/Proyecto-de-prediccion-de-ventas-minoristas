import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from app.schemas import (
    PredictRequest, PredictBatchRequest, PredictResponse,
    HealthResponse, FeaturesUsed, PredictionExplanation, HTTPErrorDetail, MetaResponse, HistoryResponse
)
from src.predict import load_model, predict_one, predict_batch
from src.features import FeatureError, HistoryNotFoundError, get_trained_stores_meta, get_history
from src.config import (
    DIM_STORES_PATH, OIL_CALENDAR_PATH, HOLIDAYS_PATH, TRAINED_FAMILIES,
    FORECAST_ORIGIN, FORECAST_HORIZON_EXTENDED, DATE_MIN, TRAIN_CUTOFF_DATE,
)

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
    {
        "name": "🏷️ Metadatos",
        "description": "Endpoints con los valores válidos para construir formularios (tiendas, familias, rango de fechas) — contrato C11.",
    },
    {
        "name": "🏷️ Contexto histórico",
        "description": "Promedio histórico REAL de ventas por tienda y familia, para comparar contra la predicción (HU-03) — contrato C13.",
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

# CORS (WP-40 · C6, WP-51): habilitado para que el frontend pueda consumir la
# API desde el navegador. En desarrollo local (Vite) se toleran orígenes
# variables de loopback vía allow_origin_regex; en producción (WP-51) se agrega
# el/los orígenes públicos del frontend desplegado a través de la variable de
# entorno CORS_ALLOWED_ORIGINS (lista separada por comas), sin la cual el
# frontend público queda bloqueado por CORS aunque ambos servicios respondan
# correctamente por separado.
_extra_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", *_extra_origins],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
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

@app.get(
    "/meta",
    response_model=MetaResponse,
    tags=["🏷️ Metadatos"],
    summary="Valores válidos para construir el formulario de predicción",
)
def meta():
    """
    Contrato C11 (WP-41): única fuente de verdad de tiendas, familias y rango de
    fechas válidos. El frontend debe consumir este endpoint en vez de hardcodear
    estas listas, para no desincronizarse si el modelo se reentrena con otro
    conjunto de tiendas o familias.
    """
    return MetaResponse(
        trained_stores=get_trained_stores_meta(),
        trained_families=TRAINED_FAMILIES,
        date_min=FORECAST_ORIGIN,
        date_max=FORECAST_HORIZON_EXTENDED,
        training_data_start=DATE_MIN,
        training_data_end=TRAIN_CUTOFF_DATE,
    )

@app.get(
    "/history",
    response_model=HistoryResponse,
    tags=["🏷️ Contexto histórico"],
    summary="Promedio histórico real de ventas para una tienda y familia",
    responses={
        200: {
            "description": "Promedio, mediana y perfil por día de la semana calculados sobre datos reales.",
            "model": HistoryResponse
        },
        404: {
            "description": "No hay histórico disponible para esa combinación de tienda y familia.",
            "model": HTTPErrorDetail
        }
    }
)
def history(
    store_nbr: int = Query(..., description="Identificador numérico de la tienda.", examples=[1]),
    family: str = Query(..., description="Categoría o familia del producto.", examples=["GROCERY I"]),
):
    """
    Contrato C13 (WP-44 / HU-03): agregado real de `data/processed/train.parquet`
    (el mismo dato con el que se entrenó el modelo, sin transformar). Nunca
    incluye datos posteriores a `max(train.date)` — no hay "reales" del futuro.
    """
    try:
        return get_history(store_nbr, family)
    except HistoryNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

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
    - `date`: Fecha de predicción. Solo pronóstico a futuro: cualquier fecha posterior
      al corte de entrenamiento del modelo (2017-08-15). Sin límite de negocio hacia
      adelante.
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
            features_used=FeaturesUsed(**result["features_used"]),
            explanation=PredictionExplanation(**result["explanation"])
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
                features_used=FeaturesUsed(**r["features_used"]),
                explanation=PredictionExplanation(**r["explanation"])
            )
            for r in results
        ]
    except FeatureError as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno en predicción batch: {str(e)}")
