from pydantic import BaseModel, Field, field_validator
import datetime as dt
from typing import Optional, List, Dict
from src.config import (
    TRAINED_STORES, TRAINED_FAMILIES,
    TRAIN_CUTOFF_DATE, FORECAST_ORIGIN, FORECAST_HORIZON_EXTENDED,
)

class PredictRequest(BaseModel):
    date: dt.date = Field(
        ...,
        description=(
            "Fecha para la estimación de ventas en formato ISO (YYYY-MM-DD). "
            f"Solo pronóstico a futuro: debe ser posterior al corte de entrenamiento "
            f"del modelo ({TRAIN_CUTOFF_DATE}). No hay límite de negocio hacia adelante "
            f"(cualquier fecha futura es válida, sujeta solo a un techo técnico de seguridad)."
        ),
        examples=["2018-08-09"]
    )
    store_nbr: int = Field(
        ...,
        description="Identificador numérico de la tienda. Debe ser una de las 20 tiendas entrenadas.",
        examples=[44]
    )
    family: str = Field(
        ...,
        description="Categoría o familia del producto. Debe pertenecer a las 33 familias reconocidas.",
        examples=["GROCERY I"]
    )
    onpromotion: float = Field(
        ...,
        ge=0,
        description="Número total o promedio de ítems de la familia que se encuentran en promoción ese día.",
        examples=[12.0]
    )

    @field_validator("store_nbr")
    @classmethod
    def validate_store(cls, v: int) -> int:
        if v not in TRAINED_STORES:
            raise ValueError(f"Tienda {v} no entrenada. Valores válidos: {TRAINED_STORES}")
        return v

    @field_validator("family")
    @classmethod
    def validate_family(cls, v: str) -> str:
        if v not in TRAINED_FAMILIES:
            raise ValueError(f"Familia '{v}' no reconocida. Familias válidas: {TRAINED_FAMILIES}")
        return v

    @field_validator("date")
    @classmethod
    def validate_date(cls, v: dt.date) -> dt.date:
        date_str = v.isoformat()
        if date_str <= TRAIN_CUTOFF_DATE:
            raise ValueError(
                f"Fecha {date_str} es anterior o igual al corte de entrenamiento del modelo "
                f"({TRAIN_CUTOFF_DATE}). Este sistema solo proyecta ventas a futuro, "
                f"desde {FORECAST_ORIGIN}."
            )
        if date_str > FORECAST_HORIZON_EXTENDED:
            raise ValueError(
                f"Fecha {date_str} fuera de rango. Límite técnico de seguridad: {FORECAST_HORIZON_EXTENDED} "
                "(no es una restricción de negocio, el sistema pronostica cualquier fecha futura razonable)."
            )
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "date": "2017-08-16",
                "store_nbr": 44,
                "family": "GROCERY I",
                "onpromotion": 12.0
            }
        }
    }

class PredictBatchRequest(BaseModel):
    items: List[PredictRequest] = Field(
        ...,
        max_length=10,
        description="Lista de solicitudes de predicción individuales (máximo 10 elementos por lote)."
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "items": [
                    {"date": "2017-08-16", "store_nbr": 44, "family": "GROCERY I", "onpromotion": 12.0},
                    {"date": "2017-08-16", "store_nbr": 1, "family": "BEVERAGES", "onpromotion": 0.0}
                ]
            }
        }
    }

class FeaturesUsed(BaseModel):
    city: str = Field(..., description="Ciudad donde se ubica la tienda (derivado de dim_stores).", examples=["Quito"])
    state: str = Field(..., description="Provincia/Estado de la tienda (derivado de dim_stores).", examples=["Pichincha"])
    type: str = Field(..., description="Tipo/Categoría de tienda A-E (derivado de dim_stores).", examples=["A"])
    cluster: int = Field(..., description="Agrupación o cluster de comportamiento de la tienda (1-17).", examples=[5])
    dcoilwtico: float = Field(..., description="Precio del barril de petróleo WTI en USD cruzado desde oil_calendar.", examples=[46.80])
    is_holiday: int = Field(..., description="Indicador binario (1 si es feriado aplicable a la tienda/ciudad, 0 si no).", examples=[0])
    is_event: int = Field(..., description="Indicador binario (1 si ocurrió un evento especial como terremoto o mundial, 0 si no).", examples=[0])
    oil_is_fallback: bool = Field(..., description="Indica si se usó el último precio del petróleo conocido como respaldo.", examples=[False])
    is_extended_horizon: bool = Field(..., description="Indica si la fecha excede el horizonte con datos de petróleo observados (pronóstico extendido, menor confianza).", examples=[False])

class FeatureContribution(BaseModel):
    """Contrato C16 (WP-55): contribución real de una feature a UNA predicción concreta."""
    feature: str = Field(..., description="Nombre técnico de la feature (trazabilidad/depuración).", examples=["day_of_week"])
    label: str = Field(..., description="Nombre en lenguaje de negocio.", examples=["Día de la semana"])
    impact_pct: float = Field(..., description="Aporte multiplicativo aproximado sobre la predicción base, con signo (TreeSHAP nativo de LightGBM, espacio log1p(sales) traducido a %).", examples=[18.4])
    narrative: str = Field(..., description="Frase en español anclada a datos históricos reales — nunca texto genérico fijo.", examples=["El modelo incrementó la predicción un 18% porque esta tienda históricamente vende más BEAUTY los viernes."])

class PredictionExplanation(BaseModel):
    """
    Contrato C16 (WP-55): explicabilidad real de la predicción, calculada con
    TreeSHAP nativo de LightGBM (Booster.predict(..., pred_contrib=True)) —
    el mismo algoritmo que shap.TreeExplainer. Ninguno de estos campos es
    texto fijo: se recalculan por cada predicción.
    """
    base_prediction: float = Field(..., description="Predicción 'neutra' del modelo (expm1 del valor base del ensamble de árboles), antes de ajustar por ninguna característica específica de esta fila.", examples=[19.72])
    top_features: List[FeatureContribution] = Field(..., description="Las features con mayor impacto absoluto en esta predicción concreta, ordenadas de mayor a menor magnitud.")
    interval_low: float = Field(..., description="Límite inferior del rango esperado.", examples=[5675.5])
    interval_high: float = Field(..., description="Límite superior del rango esperado.", examples=[6262.2])
    interval_basis: str = Field(..., description="De dónde sale el rango — el RMSE real de validación del modelo, NO un nivel de confianza inventado.", examples=["± error típico de validación (RMSE = 293.36 unidades)"])
    model_r2: float = Field(..., description="R² real de validación del modelo — qué tan bien explica la varianza de las ventas en general.", examples=[0.9568])
    caveat: Optional[str] = Field(None, description="Advertencia honesta cuando aplica (ej. fecha fuera del rango de años de entrenamiento: los árboles no extrapolan tendencia por año).")

class PredictResponse(BaseModel):
    prediction: float = Field(..., description="Predicción del volumen de ventas estimado para el día/tienda/familia en unidades físicas.", examples=[6671.22])
    unit: str = Field("unidades", description="Unidad de medida del producto.", examples=["unidades"])
    model_version: str = Field(..., description="Versión del modelo de Machine Learning que generó la inferencia.", examples=["1.0.0"])
    features_used: FeaturesUsed = Field(..., description="Desglose de las 13 características derivadas por el backend a partir de las tablas referenciales.")
    explanation: PredictionExplanation = Field(..., description="Explicabilidad real de la predicción (contrato C16, WP-55).")

    model_config = {
        "json_schema_extra": {
            "example": {
                "prediction": 6671.22,
                "unit": "unidades",
                "model_version": "1.0.0",
                "features_used": {
                    "city": "Quito",
                    "state": "Pichincha",
                    "type": "A",
                    "cluster": 5,
                    "dcoilwtico": 46.80,
                    "is_holiday": 0,
                    "is_event": 0,
                    "oil_is_fallback": False,
                    "is_extended_horizon": False
                },
                "explanation": {
                    "base_prediction": 19.72,
                    "top_features": [
                        {
                            "feature": "family", "label": "Familia de producto",
                            "impact_pct": 2353.1,
                            "narrative": "La familia de producto (GROCERY I) es un factor determinante: esta tienda vende en promedio 9723.9 unidades/día de esta categoría (histórico real, 1653 días observados) — el modelo multiplicó la predicción por aproximadamente 24.5 veces."
                        }
                    ],
                    "interval_low": 6377.9,
                    "interval_high": 6964.6,
                    "interval_basis": "± error típico de validación (RMSE = 293.36 unidades)",
                    "model_r2": 0.9568,
                    "caveat": None
                }
            }
        }
    }

class HealthResponse(BaseModel):
    status: str = Field(..., description="Estado operativo del servicio ('ok' o 'degraded').", examples=["ok"])
    model_loaded: bool = Field(..., description="Indica si el artefacto model_final.joblib está cargado en memoria.", examples=[True])
    model_version: Optional[str] = Field(None, description="Versión semántica del artefacto serializado.", examples=["1.0.0"])
    algorithm: Optional[str] = Field(None, description="Algoritmo de ML utilizado en el Pipeline.", examples=["LightGBM (LGBMRegressor)"])
    trained_at: Optional[str] = Field(None, description="Fecha en la que fue entrenado el modelo.", examples=["2026-07-28"])
    n_features: Optional[int] = Field(None, description="Número de características esperadas por el modelo (17).", examples=[17])
    reference_tables: Dict[str, bool] = Field(..., description="Disponibilidad individual de las 3 tablas Parquet de referencia.", examples=[{"dim_stores": True, "oil_calendar": True, "holidays_resolved": True}])

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "ok",
                "model_loaded": True,
                "model_version": "1.0.0",
                "algorithm": "LightGBM (LGBMRegressor)",
                "trained_at": "2026-07-28",
                "n_features": 17,
                "reference_tables": {
                    "dim_stores": True,
                    "oil_calendar": True,
                    "holidays_resolved": True
                }
            }
        }
    }

class HTTPErrorDetail(BaseModel):
    detail: str = Field(..., description="Mensaje explicativo del error en español humano.", examples=["Tienda 999 no entrenada. Valores válidos: [1, 8, 12...]"])

class StoreMeta(BaseModel):
    store_nbr: int = Field(..., description="Identificador numérico de la tienda.", examples=[44])
    city: str = Field(..., description="Ciudad donde se ubica la tienda.", examples=["Quito"])
    state: str = Field(..., description="Provincia/Estado de la tienda.", examples=["Pichincha"])

class MetaResponse(BaseModel):
    """Contrato C11 (WP-41, extendido WP-54): única fuente de verdad para los valores válidos del formulario del frontend."""
    trained_stores: List[StoreMeta] = Field(..., description="Las 20 tiendas sobre las que el modelo fue entrenado, con su ciudad y provincia.")
    trained_families: List[str] = Field(..., description="Las 33 familias de producto reconocidas por el modelo.")
    date_min: str = Field(..., description="Fecha mínima aceptada por /predict (día siguiente al corte de entrenamiento). No hay tope de negocio hacia adelante.", examples=["2017-08-16"])
    date_max: str = Field(..., description="Techo técnico de seguridad de /predict (no una fecha límite de negocio; ver training_data_end para el período real de entrenamiento).", examples=["2100-12-31"])
    training_data_start: str = Field(..., description="Primer día con datos reales de entrenamiento (contexto informativo, no limita las fechas pronosticables).", examples=["2013-01-01"])
    training_data_end: str = Field(..., description="Último día con datos reales de entrenamiento — el modelo se reentrenó con todo dato hasta esta fecha (contexto informativo).", examples=["2017-08-15"])

    model_config = {
        "json_schema_extra": {
            "example": {
                "trained_stores": [{"store_nbr": 44, "city": "Quito", "state": "Pichincha"}],
                "trained_families": ["GROCERY I", "BEVERAGES"],
                "date_min": "2017-08-16",
                "date_max": "2100-12-31",
                "training_data_start": "2013-01-01",
                "training_data_end": "2017-08-15"
            }
        }
    }

class DowPoint(BaseModel):
    day_of_week: int = Field(..., description="Día de la semana (1=domingo ... 7=sábado, misma convención que el resto del pipeline).", examples=[2])
    avg_sales: float = Field(..., description="Venta promedio real para ese día de la semana.", examples=[2377.82])

class HistoryResponse(BaseModel):
    """Contrato C13 (WP-44 / HU-03, extendido WP-55): promedio histórico REAL, agregado de data/processed/train.parquet."""
    store_nbr: int = Field(..., examples=[1])
    family: str = Field(..., examples=["GROCERY I"])
    avg_sales: float = Field(..., description="Venta diaria promedio histórica real para esta tienda y familia.", examples=[2220.85])
    median_sales: float = Field(..., description="Venta diaria mediana histórica (menos sensible a picos).", examples=[2274.0])
    n_obs: int = Field(..., description="Número de días observados históricamente para esta combinación.", examples=[1653])
    years_observed: str = Field(..., description="Rango de años reales que cubren estas observaciones (ej. '2013–2017').", examples=["2013–2017"])
    std_sales: float = Field(..., description="Desviación estándar histórica real de las ventas diarias.", examples=[512.3])
    min_sales: float = Field(..., description="Mínimo histórico real observado.", examples=[0.0])
    max_sales: float = Field(..., description="Máximo histórico real observado — antecedente de un pico de demanda.", examples=[9821.0])
    p10: float = Field(..., description="Percentil 10 histórico real.")
    p25: float = Field(..., description="Percentil 25 histórico real.")
    p75: float = Field(..., description="Percentil 75 histórico real.")
    p90: float = Field(..., description="Percentil 90 histórico real.")
    p95: float = Field(..., description="Percentil 95 histórico real.")
    by_day_of_week: List[DowPoint] = Field(..., description="Perfil de venta promedio por día de la semana (7 puntos).")

    model_config = {
        "json_schema_extra": {
            "example": {
                "store_nbr": 1,
                "family": "GROCERY I",
                "avg_sales": 2220.85,
                "median_sales": 2274.0,
                "n_obs": 1653,
                "years_observed": "2013–2017",
                "std_sales": 512.3,
                "min_sales": 0.0,
                "max_sales": 9821.0,
                "p10": 1450.0, "p25": 1820.0, "p75": 2650.0, "p90": 3100.0, "p95": 3450.0,
                "by_day_of_week": [
                    {"day_of_week": 1, "avg_sales": 1029.77},
                    {"day_of_week": 2, "avg_sales": 2377.82}
                ]
            }
        }
    }
