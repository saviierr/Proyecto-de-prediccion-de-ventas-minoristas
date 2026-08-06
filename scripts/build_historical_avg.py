"""
Genera las tablas de referencia histórica para HU-03 (Contexto, WP-44) y para las
narrativas de explicabilidad de WP-55.

Fuente: data/processed/train.parquet — el mismo dato real (agregado, sin
transformar) con el que se entrenó el modelo (WP-21/22). No se usa Spark: este
checkout no tiene lake/gold/gold_train ni PySpark instalado; ver el diagnóstico
de PLAN_WP44_CONTEXTO_HISTORICO.md, sección "WP-44.0". No se genera ningún dato
sintético — se agregan los ~1.09M registros reales usados en entrenamiento.

Cobertura verificada antes de escribir este script: las 660 combinaciones
tienda×familia y las 4.620 combinaciones tienda×familia×día-de-semana están
todas presentes (mínimo 235 observaciones cada una).

WP-55 agrega, sin tocar el dato fuente: desviación estándar, mínimo, máximo,
percentiles (p10/p25/p75/p90/p95) y rango de años observado por combinación
tienda×familia (para que el frontend pueda decir "esta predicción está en el
percentil X" o "extraordinario/típico" con datos reales, no una etiqueta fija);
y una nueva tabla store×family×mes, mismo patrón que la de día-de-semana, para
anclar la narrativa de estacionalidad mensual en datos reales.

Uso: python -m scripts.build_historical_avg   (desde la raíz del repo)
"""
import pandas as pd

from src.config import (
    PROCESSED_DIR, HISTORICAL_AVG_PATH, HISTORICAL_AVG_DOW_PATH, HISTORICAL_AVG_MONTH_PATH,
)

TRAIN_PATH = PROCESSED_DIR / "train.parquet"

# WP-55: percentiles reales de la distribución histórica por tienda×familia,
# usados por el frontend para ubicar una predicción ("percentil ~92: superior
# a lo habitual") sin necesitar acoplar GET /history a una predicción concreta.
PERCENTILES = {0.10: "p10", 0.25: "p25", 0.75: "p75", 0.90: "p90", 0.95: "p95"}


def main():
    if not TRAIN_PATH.exists():
        raise FileNotFoundError(f"No se encontró {TRAIN_PATH}")

    df = pd.read_parquet(
        TRAIN_PATH,
        columns=["store_nbr", "family", "day_of_week", "month", "year", "sales"],
    )

    grouped = df.groupby(["store_nbr", "family"], observed=True)["sales"]

    by_store_family = grouped.agg(
        avg_sales="mean",
        median_sales="median",
        n_obs="count",
        std_sales="std",
        min_sales="min",
        max_sales="max",
    ).reset_index()

    # Grupos con una sola observación dan std NaN (no hay varianza que medir);
    # se deja en 0.0 en vez de inventar un valor.
    by_store_family["std_sales"] = by_store_family["std_sales"].fillna(0.0)

    quantiles = (
        grouped.quantile(list(PERCENTILES.keys()))
        .unstack()
        .rename(columns=PERCENTILES)
        .reset_index()
    )
    by_store_family = by_store_family.merge(quantiles, on=["store_nbr", "family"])

    year_range = (
        df.groupby(["store_nbr", "family"], observed=True)["year"]
        .agg(year_min="min", year_max="max")
        .reset_index()
    )
    by_store_family = by_store_family.merge(year_range, on=["store_nbr", "family"])

    by_day_of_week = (
        df.groupby(["store_nbr", "family", "day_of_week"], observed=True)["sales"]
        .mean()
        .reset_index(name="avg_sales")
    )

    by_month = (
        df.groupby(["store_nbr", "family", "month"], observed=True)["sales"]
        .mean()
        .reset_index(name="avg_sales")
    )

    by_store_family.to_parquet(HISTORICAL_AVG_PATH, index=False)
    by_day_of_week.to_parquet(HISTORICAL_AVG_DOW_PATH, index=False)
    by_month.to_parquet(HISTORICAL_AVG_MONTH_PATH, index=False)

    print(f"OK -> {HISTORICAL_AVG_PATH} ({len(by_store_family)} filas, {len(by_store_family.columns)} cols)")
    print(f"OK -> {HISTORICAL_AVG_DOW_PATH} ({len(by_day_of_week)} filas)")
    print(f"OK -> {HISTORICAL_AVG_MONTH_PATH} ({len(by_month)} filas)")


if __name__ == "__main__":
    main()
