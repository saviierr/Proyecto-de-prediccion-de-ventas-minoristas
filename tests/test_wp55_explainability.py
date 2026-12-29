import sys
import os

import numpy as np
import pandas as pd
import joblib
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.api import app
from src.config import MODEL_PATH
from src.features import build_features
from src.explain import explain_prediction, _narrative_for_feature, _resolve_feature_names

VALID_PAYLOAD = {"date": "2018-08-09", "store_nbr": 44, "family": "GROCERY I", "onpromotion": 12.0}


def _predict_with_pipeline(date_str, store_nbr, family, onpromotion):
    """Replica exacta de src.predict.predict_one(), sin pasar por la API, para
    poder inspeccionar cada pieza intermedia (X, df_features, log_pred)."""
    model_data = joblib.load(MODEL_PATH)
    pipeline = model_data["model"]
    df_features = build_features(date_str, store_nbr, family, onpromotion)
    X = df_features[model_data["feature_cols"]].copy()
    for c in model_data.get("categorical", []):
        X[c] = X[c].astype("category")
    log_pred = pipeline.predict(X)[0]
    prediction = float(np.clip(np.expm1(log_pred), 0, None))
    return pipeline, X, df_features, model_data, prediction, log_pred


def test_1_shap_identity_matches_real_prediction():
    """
    DoD: la descomposición TreeSHAP (expected_value + suma de contribuciones)
    reproduce EXACTAMENTE el log_pred real que usa /predict — no es una
    aproximación en paralelo, es la misma predicción descompuesta en partes.
    """
    pipeline, X, df_features, model_data, prediction, log_pred = _predict_with_pipeline(
        "2018-08-09", 44, "GROCERY I", 12.0
    )
    preprocessor = pipeline.named_steps["prep"]
    estimator = pipeline.named_steps["model"]
    Xt = preprocessor.transform(X)
    contribs = np.asarray(estimator.predict(Xt, pred_contrib=True))[0]
    reconstructed = contribs[-1] + contribs[:-1].sum()
    assert abs(reconstructed - log_pred) < 1e-6


def test_2_feature_names_match_transformed_width():
    """DoD: _resolve_feature_names() trae tantos nombres como columnas produce el ColumnTransformer, ni una de más ni de menos."""
    model_data = joblib.load(MODEL_PATH)
    pipeline = model_data["model"]
    preprocessor = pipeline.named_steps["prep"]
    names = _resolve_feature_names(preprocessor)

    df_features = build_features("2018-08-09", 44, "GROCERY I", 0)
    X = df_features[model_data["feature_cols"]].copy()
    Xt = preprocessor.transform(X)

    assert len(names) == Xt.shape[1]
    assert set(names) == set(model_data["feature_cols"])


def test_3_top_features_sorted_by_absolute_impact():
    pipeline, X, df_features, model_data, prediction, _ = _predict_with_pipeline(
        "2018-08-09", 44, "GROCERY I", 12.0
    )
    result = explain_prediction(pipeline, X, df_features, model_data, prediction)
    impacts = [abs(f["impact_pct"]) for f in result["top_features"]]
    assert impacts == sorted(impacts, reverse=True)
    assert 0 < len(result["top_features"]) <= 5


def test_4_narratives_are_not_generic_placeholders():
    """DoD: ninguna narrativa es un texto fijo desconectado del resultado — todas citan una magnitud real."""
    pipeline, X, df_features, model_data, prediction, _ = _predict_with_pipeline(
        "2018-08-09", 44, "GROCERY I", 12.0
    )
    result = explain_prediction(pipeline, X, df_features, model_data, prediction)
    for f in result["top_features"]:
        assert len(f["narrative"]) > 20
        assert "%" in f["narrative"] or "veces" in f["narrative"]


def test_5_interval_is_centered_on_prediction_by_rmse():
    """DoD: el intervalo no es un nivel de confianza inventado — es prediction ± RMSE real de validación (contrato C3)."""
    pipeline, X, df_features, model_data, prediction, _ = _predict_with_pipeline(
        "2018-08-09", 44, "GROCERY I", 12.0
    )
    result = explain_prediction(pipeline, X, df_features, model_data, prediction)
    rmse = model_data["metrics"]["rmse"]
    assert abs(result["interval_high"] - prediction - rmse) < 1e-6
    assert abs(prediction - result["interval_low"] - rmse) < 1e-6
    assert "RMSE" in result["interval_basis"]
    assert abs(result["model_r2"] - model_data["metrics"]["r2"]) < 1e-9


def test_6_caveat_appears_only_beyond_training_years():
    """DoD: el caveat de extrapolación de año solo aparece para años fuera de 2013-2017, nunca dentro."""
    pipeline, X, df_features, model_data, prediction, _ = _predict_with_pipeline(
        "2017-09-01", 44, "GROCERY I", 0
    )
    result_within = explain_prediction(pipeline, X, df_features, model_data, prediction)
    assert result_within["caveat"] is None

    pipeline, X, df_features, model_data, prediction, _ = _predict_with_pipeline(
        "2018-09-01", 44, "GROCERY I", 0
    )
    result_beyond = explain_prediction(pipeline, X, df_features, model_data, prediction)
    assert result_beyond["caveat"] is not None
    assert "fuera del período de entrenamiento" in result_beyond["caveat"]


def test_7_holiday_narrative_uses_real_description():
    """DoD: la narrativa de is_holiday cita el nombre REAL del feriado (holidays_resolved.parquet), no un texto genérico "es feriado"."""
    row = pd.Series({
        "store_nbr": 44, "family": "GROCERY I", "day_of_week": 2, "month": 10,
        "year": 2017, "onpromotion": 0.0, "dcoilwtico": 45.0,
        "is_holiday": 1, "holiday_description": "Independencia de Guayaquil",
    })
    narrative = _narrative_for_feature("is_holiday", 12.0, row, None)
    assert "Independencia de Guayaquil" in narrative


def _narrative_for_date(feature, date_str):
    """Narrativa de `feature` con la fila real de build_features() para esa fecha (tienda 38, BREAD/BAKERY)."""
    df_features = build_features(date_str, 38, "BREAD/BAKERY", 5)
    row = df_features.iloc[0].copy()
    row["holiday_description"] = df_features.attrs.get("holiday_description")
    return _narrative_for_feature(feature, 12.0, row, None)


def test_7b_weekend_narrative_on_friday_says_weekday():
    """2017-08-25 es viernes: la narrativa de is_weekend no debe afirmar que es fin de semana."""
    narrative = _narrative_for_date("is_weekend", "2017-08-25")
    assert narrative.startswith("Ser día entre semana")
    assert "fin de semana" not in narrative


def test_7c_weekend_narrative_on_saturday_says_weekend():
    """2017-08-26 es sábado."""
    assert _narrative_for_date("is_weekend", "2017-08-26").startswith("Ser fin de semana")


def test_7d_ordinary_date_is_not_described_as_holiday_or_event():
    """2017-08-25 no es feriado ni evento: ambas narrativas deben decirlo."""
    assert _narrative_for_date("is_holiday", "2017-08-25").startswith("No tratarse de un feriado")
    assert _narrative_for_date("is_event", "2017-08-25").startswith("No tratarse de un evento especial")


def test_7e_holiday_is_not_described_as_event_and_vice_versa():
    """La descripción de la fecha es compartida: solo debe citarla el indicador que vale 1."""
    # 2013-01-01: feriado nacional, sin evento.
    assert _narrative_for_date("is_holiday", "2013-01-01").startswith("La fecha corresponde a")
    assert _narrative_for_date("is_event", "2013-01-01").startswith("No tratarse de un evento especial")
    # 2013-05-12: evento nacional, sin feriado.
    assert _narrative_for_date("is_event", "2013-05-12").startswith("La fecha corresponde a")
    assert _narrative_for_date("is_holiday", "2013-05-12").startswith("No tratarse de un feriado")


def test_8_predict_endpoint_includes_explanation_contract():
    """DoD (C16): POST /predict responde con la explicación completa, no solo prediction/features_used."""
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID_PAYLOAD)
        assert response.status_code == 200
        data = response.json()
        exp = data["explanation"]
        assert "base_prediction" in exp
        assert len(exp["top_features"]) > 0
        assert exp["interval_low"] <= data["prediction"] <= exp["interval_high"]
        assert "RMSE" in exp["interval_basis"]
        assert 0 <= exp["model_r2"] <= 1
        for f in exp["top_features"]:
            assert set(f.keys()) == {"feature", "label", "impact_pct", "narrative"}


def test_9_predict_batch_items_each_carry_their_own_explanation():
    """DoD: /predict/batch no comparte una sola explicación entre ítems — cada fila trae la suya."""
    payload = {
        "items": [
            {"date": "2018-08-09", "store_nbr": 44, "family": "GROCERY I", "onpromotion": 12.0},
            {"date": "2018-08-09", "store_nbr": 1, "family": "BEVERAGES", "onpromotion": 0.0},
        ]
    }
    with TestClient(app) as client:
        response = client.post("/predict/batch", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data[0]["explanation"]["top_features"] != data[1]["explanation"]["top_features"]


def test_10_history_endpoint_includes_distribution_and_years():
    """DoD: GET /history expone el período real de años y una distribución real (percentiles), no solo el promedio."""
    with TestClient(app) as client:
        response = client.get("/history", params={"store_nbr": 44, "family": "GROCERY I"})
        assert response.status_code == 200
        data = response.json()
        assert data["years_observed"] == "2013–2017"
        assert data["min_sales"] <= data["p10"] <= data["p25"] <= data["median_sales"] <= data["p75"] <= data["p90"] <= data["p95"] <= data["max_sales"]
