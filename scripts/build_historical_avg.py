"""
Genera las tablas de referencia histórica para HU-03 (Contexto, WP-44).

Fuente: data/processed/train.parquet — el mismo dato real (agregado, sin
transformar) con el que se entrenó el modelo (WP-21/22). No se usa Spark: este
checkout no tiene lake/gold/gold_train ni PySpark instalado; ver el diagnóstico
de PLAN_WP44_CONTEXTO_HISTORICO.md, sección "WP-44.0". No se genera ningún dato
sintético — se agregan los ~1.09M registros reales usados en entrenamiento.

Cobertura verificada antes de escribir este script: las 660 combinaciones
tienda×familia y las 4.620 combinaciones tienda×familia×día-de-semana están
todas presentes (mínimo 235 observaciones cada una).

Uso: python -m scripts.build_historical_avg   (desde la raíz del repo)
"""
import pandas as pd

from src.config import PROCESSED_DIR, HISTORICAL_AVG_PATH, HISTORICAL_AVG_DOW_PATH

TRAIN_PATH = PROCESSED_DIR / "train.parquet"


def main():
    if not TRAIN_PATH.exists():
        raise FileNotFoundError(f"No se encontró {TRAIN_PATH}")

    df = pd.read_parquet(TRAIN_PATH, columns=["store_nbr", "family", "day_of_week", "sales"])

    by_store_family = (
        df.groupby(["store_nbr", "family"], observed=True)["sales"]
        .agg(avg_sales="mean", median_sales="median", n_obs="count")
        .reset_index()
    )

    by_day_of_week = (
        df.groupby(["store_nbr", "family", "day_of_week"], observed=True)["sales"]
        .mean()
        .reset_index(name="avg_sales")
    )

    by_store_family.to_parquet(HISTORICAL_AVG_PATH, index=False)
    by_day_of_week.to_parquet(HISTORICAL_AVG_DOW_PATH, index=False)

    print(f"OK -> {HISTORICAL_AVG_PATH} ({len(by_store_family)} filas)")
    print(f"OK -> {HISTORICAL_AVG_DOW_PATH} ({len(by_day_of_week)} filas)")


if __name__ == "__main__":
    main()
