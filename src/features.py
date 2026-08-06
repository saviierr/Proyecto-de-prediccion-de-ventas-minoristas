import pandas as pd
import numpy as np
import math
from datetime import datetime
from functools import lru_cache
from src.config import (
    DIM_STORES_PATH, OIL_CALENDAR_PATH, HOLIDAYS_PATH,
    HISTORICAL_AVG_PATH, HISTORICAL_AVG_DOW_PATH, HISTORICAL_AVG_MONTH_PATH,
    FEATURE_COLS, DATE_MIN, DATE_MAX, TRAINED_FAMILIES, TRAINED_STORES
)

class FeatureError(Exception):
    pass

class UnknownStoreError(FeatureError):
    pass

class UnknownFamilyError(FeatureError):
    pass

class DateOutOfRangeError(FeatureError):
    pass

class HistoryNotFoundError(Exception):
    """
    Deliberadamente NO hereda de FeatureError: ese handler siempre responde 422
    (dato de entrada inválido). No tener histórico para una combinación válida
    es un 404 (recurso no encontrado), contrato C13.
    """
    pass

@lru_cache(maxsize=1)
def _load_dim_stores():
    df = pd.read_parquet(DIM_STORES_PATH)
    return df.set_index("store_nbr").to_dict(orient="index")

@lru_cache(maxsize=1)
def _load_oil_calendar():
    df = pd.read_parquet(OIL_CALENDAR_PATH)
    df["date"] = pd.to_datetime(df["date"])
    last_known_oil = df.loc[df["date"] == pd.to_datetime("2017-08-31"), "dcoilwtico"].values[0]
    return df.set_index("date")["dcoilwtico"].to_dict(), last_known_oil

@lru_cache(maxsize=1)
def _load_holidays():
    return pd.read_parquet(HOLIDAYS_PATH)

def get_trained_stores_meta() -> list[dict]:
    """Metadatos (ciudad/estado) de las tiendas entrenadas, para el contrato C11 (GET /meta)."""
    stores = _load_dim_stores()
    return [
        {"store_nbr": s, "city": stores[s]["city"], "state": stores[s]["state"]}
        for s in TRAINED_STORES
    ]

@lru_cache(maxsize=1)
def _load_historical_avg():
    return pd.read_parquet(HISTORICAL_AVG_PATH)

@lru_cache(maxsize=1)
def _load_historical_avg_dow():
    return pd.read_parquet(HISTORICAL_AVG_DOW_PATH)

@lru_cache(maxsize=1)
def _load_historical_avg_month():
    return pd.read_parquet(HISTORICAL_AVG_MONTH_PATH)

def get_historical_context(store_nbr: int, family: str) -> dict | None:
    """
    Snapshot histórico real para una tienda+familia (WP-55): promedio, mediana,
    desviación estándar, mínimo/máximo y percentiles reales — fuente única para
    las narrativas de src/explain.py y para GET /history. None si no hay
    histórico (no debería ocurrir para tienda/familia entrenadas, ver WP-44).
    """
    avg_df = _load_historical_avg()
    row = avg_df[(avg_df["store_nbr"] == store_nbr) & (avg_df["family"] == family)]
    if row.empty:
        return None
    r = row.iloc[0]
    return {
        "avg_sales": float(r["avg_sales"]),
        "median_sales": float(r["median_sales"]),
        "n_obs": int(r["n_obs"]),
        "std_sales": float(r["std_sales"]),
        "min_sales": float(r["min_sales"]),
        "max_sales": float(r["max_sales"]),
        "p10": float(r["p10"]),
        "p25": float(r["p25"]),
        "p75": float(r["p75"]),
        "p90": float(r["p90"]),
        "p95": float(r["p95"]),
        "year_min": int(r["year_min"]),
        "year_max": int(r["year_max"]),
    }

def get_historical_avg_for_day_of_week(store_nbr: int, family: str, day_of_week: int) -> float | None:
    """Promedio histórico real de ESE día de la semana (WP-44/WP-55), o None si no hay fila."""
    dow_df = _load_historical_avg_dow()
    row = dow_df[
        (dow_df["store_nbr"] == store_nbr) & (dow_df["family"] == family)
        & (dow_df["day_of_week"] == day_of_week)
    ]
    return float(row.iloc[0]["avg_sales"]) if not row.empty else None

def get_historical_avg_for_month(store_nbr: int, family: str, month: int) -> float | None:
    """Promedio histórico real de ESE mes (WP-55), o None si no hay fila."""
    month_df = _load_historical_avg_month()
    row = month_df[
        (month_df["store_nbr"] == store_nbr) & (month_df["family"] == family)
        & (month_df["month"] == month)
    ]
    return float(row.iloc[0]["avg_sales"]) if not row.empty else None

def get_history(store_nbr: int, family: str) -> dict:
    """Contrato C13 (WP-44 / HU-03, extendido WP-55): promedio histórico real por tienda+familia."""
    ctx = get_historical_context(store_nbr, family)
    if ctx is None:
        raise HistoryNotFoundError("No hay histórico disponible para esa tienda y familia.")

    dow_df = _load_historical_avg_dow()
    dow_rows = (
        dow_df[(dow_df["store_nbr"] == store_nbr) & (dow_df["family"] == family)]
        .sort_values("day_of_week")
    )

    years_observed = (
        str(ctx["year_min"]) if ctx["year_min"] == ctx["year_max"]
        else f"{ctx['year_min']}–{ctx['year_max']}"
    )

    return {
        "store_nbr": store_nbr,
        "family": family,
        "avg_sales": ctx["avg_sales"],
        "median_sales": ctx["median_sales"],
        "n_obs": ctx["n_obs"],
        "years_observed": years_observed,
        "std_sales": ctx["std_sales"],
        "min_sales": ctx["min_sales"],
        "max_sales": ctx["max_sales"],
        "p10": ctx["p10"],
        "p25": ctx["p25"],
        "p75": ctx["p75"],
        "p90": ctx["p90"],
        "p95": ctx["p95"],
        "by_day_of_week": [
            {"day_of_week": int(d["day_of_week"]), "avg_sales": float(d["avg_sales"])}
            for _, d in dow_rows.iterrows()
        ],
    }

def build_features(date_str: str, store_nbr: int, family: str, onpromotion: float) -> pd.DataFrame:
    stores = _load_dim_stores()
    oil_dict, last_known_oil = _load_oil_calendar()
    holidays_df = _load_holidays()
    
    if date_str < DATE_MIN or date_str > DATE_MAX:
        raise DateOutOfRangeError(f"Fecha {date_str} fuera de rango permitido ({DATE_MIN} a {DATE_MAX})")
        
    if store_nbr not in stores:
        raise UnknownStoreError(
            f"Tienda {store_nbr} no entrenada. Tiendas válidas: {TRAINED_STORES}"
        )
    
    if family not in TRAINED_FAMILIES:
        raise UnknownFamilyError(
            f"Familia '{family}' no reconocida. Familias válidas: {TRAINED_FAMILIES}"
        )
        
    ts = pd.to_datetime(date_str)
    
    store_info = stores[store_nbr]
    city = store_info["city"]
    state = store_info["state"]
    stype = store_info["type"]
    cluster = store_info["cluster"]
    
    year = ts.year
    month = ts.month
    quarter = ts.quarter
    day_of_year = ts.dayofyear
    
    dow_pandas = ts.weekday()
    day_of_week = 1 if dow_pandas == 6 else dow_pandas + 2
    is_weekend = int(day_of_week in (1, 7))
    
    week_of_month = math.ceil(ts.day / 7.0)
    
    if ts > pd.to_datetime("2017-08-31"):
        dcoilwtico = last_known_oil
        oil_is_fallback = True
    else:
        dcoilwtico = oil_dict.get(ts, last_known_oil)
        oil_is_fallback = False
        
    is_holiday = 0
    is_event = 0
    holiday_description = None
    event_description = None

    day_holidays = holidays_df[holidays_df["date"] == ts]
    if not day_holidays.empty:
        has_workday = (day_holidays["is_workday"] == True).any()
        for _, row in day_holidays.iterrows():
            if row["type"] == "Event":
                is_event = 1
                event_description = row["description"]
                continue

            if not has_workday:
                loc = row["locale"]
                loc_name = row["locale_name"]
                if loc == "National":
                    is_holiday = 1
                    holiday_description = row["description"]
                elif loc == "Regional" and loc_name == state:
                    is_holiday = 1
                    holiday_description = row["description"]
                elif loc == "Local" and loc_name == city:
                    is_holiday = 1
                    holiday_description = row["description"]

    holiday_description = holiday_description or event_description

    row_dict = {
        "store_nbr": store_nbr,
        "family": family,
        "city": city,
        "state": state,
        "type": stype,
        "cluster": cluster,
        "onpromotion": onpromotion,
        "dcoilwtico": dcoilwtico,
        "is_holiday": is_holiday,
        "is_event": is_event,
        "year": year,
        "month": month,
        "quarter": quarter,
        "day_of_week": day_of_week,
        "day_of_year": day_of_year,
        "is_weekend": is_weekend,
        "week_of_month": week_of_month
    }
    
    df = pd.DataFrame([row_dict], columns=FEATURE_COLS)
    df.attrs["oil_is_fallback"] = oil_is_fallback
    df.attrs["holiday_description"] = holiday_description
    return df

def build_features_batch(records: list[dict]) -> pd.DataFrame:
    dfs = [build_features(r["date"], r["store_nbr"], r["family"], r["onpromotion"]) for r in records]
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame(columns=FEATURE_COLS)
