# pyrefly: ignore [missing-import]
import joblib
import numpy as np
from functools import lru_cache
from src.config import MODEL_PATH, FEATURE_COLS, FORECAST_HORIZON_OBSERVED
from src.features import build_features
from src.explain import explain_prediction

@lru_cache(maxsize=1)
def load_model() -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"El artefacto del modelo no se encontró en {MODEL_PATH}")
        
    model_data = joblib.load(MODEL_PATH)
    
    if model_data.get("feature_cols") != FEATURE_COLS:
        raise RuntimeError("Las características del modelo no coinciden con src.config.FEATURE_COLS")
        
    return model_data

# NOTA DE DISEÑO (WP-31 / WP-23):
# El artefacto 'model_final.joblib' contiene un 'Pipeline' de sklearn que ya incluye
# el 'OrdinalEncoder' para las variables categóricas. Por lo tanto, el preprocesamiento
# de codificación y regresión se ejecuta automáticamente dentro de 'model.predict()'.
# El archivo 'data/processed/preprocess_bundle.joblib' es solo un artefacto de auditoría.

def predict_one(date_str: str, store_nbr: int, family: str, onpromotion: float) -> dict:
    model_data = load_model()
    model = model_data["model"]
    
    df_features = build_features(date_str, store_nbr, family, onpromotion)
    
    X = df_features[model_data["feature_cols"]].copy()
    for c in model_data.get("categorical", []):
        if c in X.columns:
            X[c] = X[c].astype("category")
        
    log_pred = model.predict(X)[0]
    prediction = np.clip(np.expm1(log_pred), 0, None)

    features_used = {
        "city": df_features["city"].iloc[0],
        "state": df_features["state"].iloc[0],
        "type": df_features["type"].iloc[0],
        "cluster": int(df_features["cluster"].iloc[0]),
        "dcoilwtico": float(df_features["dcoilwtico"].iloc[0]),
        "is_holiday": int(df_features["is_holiday"].iloc[0]),
        "is_event": int(df_features["is_event"].iloc[0]),
        "oil_is_fallback": df_features.attrs.get("oil_is_fallback", False),
        "is_extended_horizon": date_str > FORECAST_HORIZON_OBSERVED
    }

    # WP-55: explicabilidad real por predicción (TreeSHAP nativo de LightGBM),
    # no un texto fijo — ver src/explain.py.
    explanation = explain_prediction(model, X, df_features, model_data, float(prediction))

    return {
        "prediction": float(prediction),
        "features_used": features_used,
        "explanation": explanation,
    }

def predict_batch(records: list[dict]) -> list[dict]:
    """
    Ejecuta la inferencia para una lista de registros.
    Cada registro dict debe contener: 'date', 'store_nbr', 'family', 'onpromotion'.
    """
    results = []
    for r in records:
        res = predict_one(
            date_str=str(r["date"]),
            store_nbr=int(r["store_nbr"]),
            family=str(r["family"]),
            onpromotion=float(r["onpromotion"])
        )
        results.append(res)
    return results

