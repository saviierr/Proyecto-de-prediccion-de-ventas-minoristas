from pathlib import Path

# Rutas del proyecto

# Raíz del repositorio
ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
REFERENCE_DIR = DATA_DIR / "reference"
PROCESSED_DIR = DATA_DIR / "processed"

DIM_STORES_PATH = REFERENCE_DIR / "dim_stores.parquet"
OIL_CALENDAR_PATH = REFERENCE_DIR / "oil_calendar.parquet"
HOLIDAYS_PATH = REFERENCE_DIR / "holidays_resolved.parquet"

# Contrato C12 (WP-44, extendido WP-55): generadas por scripts/build_historical_avg.py
# a partir de data/processed/train.parquet (mismo dato real con el que se entrenó el modelo).
HISTORICAL_AVG_PATH = REFERENCE_DIR / "historical_avg.parquet"
HISTORICAL_AVG_DOW_PATH = REFERENCE_DIR / "historical_avg_dow.parquet"
HISTORICAL_AVG_MONTH_PATH = REFERENCE_DIR / "historical_avg_month.parquet"

LAKE_DIR = ROOT_DIR / "lake"

MODELS_DIR = ROOT_DIR / "models"
MODEL_PATH = MODELS_DIR / "model_final.joblib"

NOTEBOOKS_DIR = ROOT_DIR / "notebooks"

DOCS_DIR = ROOT_DIR / "docs"

DESIGN_DIR = ROOT_DIR / "design"

APP_DIR = ROOT_DIR / "app"

# ==========================
# Contrato C2
# ==========================

# Fe de erratas: El plan WP-30 original especificaba 16 features,
# pero el artefacto entrenado contiene 17 features ya que incluye
# 'is_event'. Se ajustó FEATURE_COLS a 17 para coincidir.
FEATURE_COLS = [
    "store_nbr",
    "family",
    "city",
    "state",
    "type",
    "cluster",
    "onpromotion",
    "dcoilwtico",
    "is_holiday",
    "is_event",
    "year",
    "month",
    "quarter",
    "day_of_week",
    "day_of_year",
    "is_weekend",
    "week_of_month",
]

TARGET_RAW = "sales"
TARGET = "log_sales"
TARGET_TRANSFORM = "log1p"

CATEGORICAL = [
    "family",
    "city",
    "state",
    "type",
]

NUMERIC = [c for c in FEATURE_COLS if c not in CATEGORICAL]

# Derivado del parquet de entrenamiento original (WP-10)
TRAINED_STORES = [1, 8, 12, 14, 17, 18, 23, 25, 27, 32, 33, 34, 36, 37, 38, 44, 45, 47, 51, 52]

DATE_MIN = "2013-01-01"

# WP-54: DATE_MAX ya NO es un límite de negocio (no representa "hasta dónde
# llegan los datos históricos"). Es únicamente un techo técnico de seguridad
# para evitar fechas absurdas (ej. año 9999, que rompe pd.Timestamp). El
# sistema debe aceptar cualquier fecha futura razonable — holidays_resolved.parquet
# no tiene cobertura más allá de 2017-12-26, pero build_features() ya degrada con
# gracia (is_holiday/is_event = 0 si no hay fila) en vez de fallar, así que no hay
# necesidad de atar DATE_MAX a esa cobertura.
DATE_MAX = "2100-12-31"

# Contrato C14 (WP-53/54): rango público de pronóstico, distinto de DATE_MIN/DATE_MAX
# (esos gobiernan la cobertura interna de build_features(), no lo que el producto
# ofrece como "predicción"). El modelo final se reentrena con todo date <=
# TRAIN_CUTOFF_DATE (ver Preprocesamiento_y_muestreo.ipynb) — predecir en o antes
# de esa fecha no sería un pronóstico, sería reconsultar un dato ya memorizado.
# FORECAST_HORIZON_EXTENDED hereda el techo técnico de DATE_MAX: no hay tope de
# negocio para "qué tan al futuro" se puede pronosticar, solo el suelo (FORECAST_ORIGIN).
TRAIN_CUTOFF_DATE = "2017-08-15"
FORECAST_ORIGIN = "2017-08-16"              # primer día pronosticable
FORECAST_HORIZON_OBSERVED = "2017-08-31"    # límite con dcoilwtico real (fin test Kaggle)
FORECAST_HORIZON_EXTENDED = DATE_MAX        # techo técnico, no de negocio (ver arriba)

RANDOM_SEED = 42

# Las 33 familias de producto vistas en entrenamiento (derivadas de data/processed/train.parquet)
TRAINED_FAMILIES = [
    "AUTOMOTIVE", "BABY CARE", "BEAUTY", "BEVERAGES", "BOOKS",
    "BREAD/BAKERY", "CELEBRATION", "CLEANING", "DAIRY", "DELI",
    "EGGS", "FROZEN FOODS", "GROCERY I", "GROCERY II", "HARDWARE",
    "HOME AND KITCHEN I", "HOME AND KITCHEN II", "HOME APPLIANCES",
    "HOME CARE", "LADIESWEAR", "LAWN AND GARDEN", "LINGERIE",
    "LIQUOR,WINE,BEER", "MAGAZINES", "MEATS", "PERSONAL CARE",
    "PET SUPPLIES", "PLAYERS AND ELECTRONICS", "POULTRY",
    "PREPARED FOODS", "PRODUCE", "SCHOOL AND OFFICE SUPPLIES", "SEAFOOD",
]

# Artefacto de preprocesamiento del WP-23 (solo para referencia/auditoría).
# No se usa en inferencia porque el Pipeline de sklearn en model_final.joblib
# ya incluye el OrdinalEncoder internamente.
PREPROCESS_BUNDLE_PATH = PROCESSED_DIR / "preprocess_bundle.joblib"