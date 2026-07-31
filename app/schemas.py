from pydantic import BaseModel, Field, field_validator
import datetime as dt
from typing import Optional, List, Dict
from src.config import TRAINED_STORES, TRAINED_FAMILIES, DATE_MIN, DATE_MAX

class PredictRequest(BaseModel):
    date: dt.date = Field(
        ...,
        description="Fecha para la estimación de ventas en formato ISO (YYYY-MM-DD). Rango permitido: 2013-01-01 a 2017-12-26.",
        examples=["2017-08-16"]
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
        if date_str < DATE_MIN or date_str > DATE_MAX:
            raise ValueError(f"Fecha {date_str} fuera de rango. Valores válidos: {DATE_MIN} a {DATE_MAX}")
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

class PredictResponse(BaseModel):
    prediction: float = Field(..., description="Predicción del volumen de ventas estimado para el día/tienda/familia en unidades físicas.", examples=[6671.22])
    unit: str = Field("unidades", description="Unidad de medida del producto.", examples=["unidades"])
    model_version: str = Field(..., description="Versión del modelo de Machine Learning que generó la inferencia.", examples=["1.0.0"])
    features_used: FeaturesUsed = Field(..., description="Desglose de las 13 características derivadas por el backend a partir de las tablas referenciales.")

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
                    "oil_is_fallback": False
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
