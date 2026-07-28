from pathlib import Path

# Rutas del proyecto

# Raíz del repositorio
ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
REFERENCE_DIR = DATA_DIR / "reference"

LAKE_DIR = ROOT_DIR / "lake"

MODELS_DIR = ROOT_DIR / "models"

NOTEBOOKS_DIR = ROOT_DIR / "notebooks"

DOCS_DIR = ROOT_DIR / "docs"

DESIGN_DIR = ROOT_DIR / "design"

APP_DIR = ROOT_DIR / "app"

# ==========================
# Contrato C2
# ==========================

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
    "year",
    "month",
    "quarter",
    "day_of_week",
    "day_of_year",
    "is_weekend",
    "week_of_month",
]

TARGET = "sales"

CATEGORICAL = [
    "family",
    "city",
    "state",
    "type",
]