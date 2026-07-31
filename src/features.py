import pandas as pd
import numpy as np
import math
from datetime import datetime
from functools import lru_cache
from src.config import (
    DIM_STORES_PATH, OIL_CALENDAR_PATH, HOLIDAYS_PATH,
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
    
    day_holidays = holidays_df[holidays_df["date"] == ts]
    if not day_holidays.empty:
        has_workday = (day_holidays["is_workday"] == True).any()
        for _, row in day_holidays.iterrows():
            if row["type"] == "Event":
                is_event = 1
                continue
                
            if not has_workday:
                loc = row["locale"]
                loc_name = row["locale_name"]
                if loc == "National":
                    is_holiday = 1
                elif loc == "Regional" and loc_name == state:
                    is_holiday = 1
                elif loc == "Local" and loc_name == city:
                    is_holiday = 1
                    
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
    return df

def build_features_batch(records: list[dict]) -> pd.DataFrame:
    dfs = [build_features(r["date"], r["store_nbr"], r["family"], r["onpromotion"]) for r in records]
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame(columns=FEATURE_COLS)
