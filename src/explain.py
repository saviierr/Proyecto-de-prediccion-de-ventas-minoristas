"""
WP-55: explicabilidad real por predicción.

Usa TreeSHAP nativo de LightGBM (Booster.predict(..., pred_contrib=True)) — el
mismo algoritmo exacto que `shap.TreeExplainer`, sin depender del paquete `shap`
(no instalado; ver docs/WP-55_resultados_explicabilidad.md para el porqué).

El target del modelo es log1p(sales), así que las contribuciones SHAP viven en
espacio logarítmico. Se traducen a "impacto %" con una aproximación multiplicativa
estándar (exp(contribución) - 1) — exacta si el target fuera log(x); el error es
despreciable para ventas > 10 unidades. Ver PredictionExplanation en app/schemas.py.

Cada narrativa se ancla en datos reales ya existentes (historical_avg*.parquet,
holidays_resolved.parquet vía build_features()) — ninguna frase es texto fijo
desconectado del resultado.
"""
import math

import numpy as np
import pandas as pd

from src.config import TRAIN_CUTOFF_DATE
from src.features import (
    get_historical_context, get_historical_avg_for_day_of_week, get_historical_avg_for_month,
)

TOP_N = 5
TRAIN_CUTOFF_YEAR = int(TRAIN_CUTOFF_DATE[:4])

FEATURE_LABELS = {
    "store_nbr": "Tienda",
    "family": "Familia de producto",
    "city": "Ciudad",
    "state": "Provincia",
    "type": "Tipo de tienda",
    "cluster": "Grupo de comportamiento de tienda",
    "onpromotion": "Unidades en promoción",
    "dcoilwtico": "Precio del petróleo",
    "is_holiday": "Feriado",
    "is_event": "Evento especial",
    "year": "Año",
    "month": "Mes",
    "quarter": "Trimestre",
    "day_of_week": "Día de la semana",
    "day_of_year": "Día del año",
    "is_weekend": "Fin de semana",
    "week_of_month": "Semana del mes",
}

DOW_NAMES = {1: "domingo", 2: "lunes", 3: "martes", 4: "miércoles", 5: "jueves", 6: "viernes", 7: "sábado"}
MONTH_NAMES = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
    7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre",
}

STORE_LIKE_FEATURES = {"store_nbr", "city", "state", "type", "cluster"}


def _resolve_feature_names(preprocessor) -> list[str]:
    """
    Nombres de columna en el MISMO orden que produce ColumnTransformer.transform()
    — leídos de transformers_ en tiempo real (no hardcodeados), para no
    desalinearse si el pipeline se reentrena con otro split categóricas/numéricas.
    """
    names = []
    for _, _, cols in preprocessor.transformers_:
        if cols in ("drop", None):
            continue
        names.extend(list(cols))
    return names


def _impact_clause(impact_pct: float) -> str:
    """
    Frase de magnitud lista para insertar después de "el modelo {verbo}...".
    Un dataset con alta proporción de ceros (ver WP-20) produce un baseline
    global bajo, así que algunas contribuciones superan +150% en términos
    porcentuales — a esa escala un porcentaje deja de ser intuitivo, así que
    se cambia a lenguaje multiplicativo ("X veces") en vez de mostrar un
    número como "+2353%".
    """
    factor = 1 + impact_pct / 100
    if impact_pct >= 150:
        return f"multiplicó la predicción por aproximadamente {factor:.1f} veces"
    if impact_pct <= -60 and factor > 0:
        return f"redujo la predicción a aproximadamente {factor:.2f} veces su valor"
    verb = "incrementó" if impact_pct >= 0 else "redujo"
    return f"{verb} la predicción un {abs(impact_pct):.0f}%"


def _narrative_for_feature(feature: str, impact_pct: float, row: pd.Series, store_ctx: dict | None) -> str:
    clause = _impact_clause(impact_pct)
    family = row["family"]

    if feature == "day_of_week":
        dow = int(row["day_of_week"])
        dow_avg = get_historical_avg_for_day_of_week(int(row["store_nbr"]), family, dow)
        if dow_avg is not None and store_ctx and store_ctx["avg_sales"] > 0:
            rel = (dow_avg / store_ctx["avg_sales"] - 1) * 100
            comparativo = "más" if rel >= 0 else "menos"
            return (
                f"El modelo {clause} porque esta tienda históricamente vende un {abs(rel):.0f}% "
                f"{comparativo} de {family} los {DOW_NAMES[dow]} que en un día promedio."
            )
        return f"El día de la semana ({DOW_NAMES[dow]}) {clause}."

    if feature == "month":
        month = int(row["month"])
        month_avg = get_historical_avg_for_month(int(row["store_nbr"]), family, month)
        if month_avg is not None and store_ctx and store_ctx["avg_sales"] > 0:
            rel = (month_avg / store_ctx["avg_sales"] - 1) * 100
            comparativo = "superior" if rel >= 0 else "inferior"
            return (
                f"El mes de {MONTH_NAMES[month]} presenta una demanda histórica {abs(rel):.0f}% "
                f"{comparativo} al promedio para {family} en esta tienda, por lo que el modelo {clause}."
            )
        return f"El mes ({MONTH_NAMES[month]}) {clause} por estacionalidad."

    if feature == "family":
        if store_ctx and store_ctx["avg_sales"] > 0:
            return (
                f"La familia de producto ({family}) es un factor determinante: esta tienda vende "
                f"en promedio {store_ctx['avg_sales']:.1f} unidades/día de esta categoría (histórico "
                f"real, {store_ctx['n_obs']} días observados) — el modelo {clause}."
            )
        return f"La familia de producto ({family}) — el modelo {clause}."

    if feature in STORE_LIKE_FEATURES:
        if store_ctx and store_ctx["avg_sales"] > 0:
            return (
                f"Esta tienda vende en promedio {store_ctx['avg_sales']:.1f} unidades/día de "
                f"{family} (histórico real, {store_ctx['n_obs']} días observados) — el modelo "
                f"{clause} por el perfil propio de esta tienda."
            )
        return f"El perfil de esta tienda — el modelo {clause}."

    if feature == "onpromotion":
        n = row["onpromotion"]
        if n and n > 0:
            return (
                f"La promoción activa ({n:g} unidades) — el modelo {clause}, consistente con el "
                "patrón aprendido durante el entrenamiento: más unidades en promoción se asocian a "
                "mayor demanda."
            )
        return f"La ausencia de promoción — el modelo {clause}, según el patrón aprendido en entrenamiento."

    if feature == "dcoilwtico":
        return (
            f"El precio del petróleo (${row['dcoilwtico']:.2f}) — el modelo {clause}, una relación "
            "aprendida durante el entrenamiento entre este rango de precio y la demanda."
        )

    if feature in ("is_holiday", "is_event"):
        tipo = "feriado" if feature == "is_holiday" else "evento especial"
        if not row[feature]:
            return f"No tratarse de un {tipo} — el modelo {clause}."
        desc = row.get("holiday_description")
        if desc:
            return f"La fecha corresponde a {desc} ({tipo}) — el modelo {clause} para este tipo de día."
        return f"Tratarse de un {tipo} — el modelo {clause}."

    if feature == "is_weekend":
        if row["is_weekend"]:
            return f"Ser fin de semana — el modelo {clause}."
        return f"Ser día entre semana — el modelo {clause}."

    if feature == "year":
        year = int(row["year"])
        if year > TRAIN_CUTOFF_YEAR:
            return (
                f"El año {year} está fuera del período de entrenamiento (2013-{TRAIN_CUTOFF_YEAR}); "
                "el modelo no puede aprender una tendencia real para años que nunca vio, así que "
                f"este factor pesa poco y no debe interpretarse como una proyección de tendencia "
                "año a año."
            )
        return f"El año {year} — el modelo {clause}."

    return f"{FEATURE_LABELS.get(feature, feature)} — el modelo {clause}."


def explain_prediction(pipeline, X: pd.DataFrame, df_features: pd.DataFrame, model_data: dict, prediction: float) -> dict:
    """
    Descompone la predicción de `pipeline` en la contribución real de cada
    feature (TreeSHAP nativo de LightGBM) y genera una narrativa en español
    anclada a datos históricos reales para las top TOP_N por magnitud de impacto.
    """
    preprocessor = pipeline.named_steps["prep"]
    estimator = pipeline.named_steps["model"]

    X_transformed = preprocessor.transform(X)
    contribs = np.asarray(estimator.predict(X_transformed, pred_contrib=True))[0]

    feature_names = _resolve_feature_names(preprocessor)
    expected_value = float(contribs[-1])
    per_feature = contribs[:-1]

    row = df_features.iloc[0].copy()
    row["holiday_description"] = df_features.attrs.get("holiday_description")

    store_ctx = get_historical_context(int(row["store_nbr"]), row["family"])

    contributions = []
    for name, contrib in zip(feature_names, per_feature):
        impact_pct = (math.exp(float(contrib)) - 1) * 100
        contributions.append({
            "feature": name,
            "label": FEATURE_LABELS.get(name, name),
            "impact_pct": impact_pct,
            "narrative": _narrative_for_feature(name, impact_pct, row, store_ctx),
        })

    contributions.sort(key=lambda c: abs(c["impact_pct"]), reverse=True)

    rmse = float(model_data["metrics"]["rmse"])
    r2 = float(model_data["metrics"]["r2"])
    base_prediction = float(np.expm1(expected_value))

    caveat = None
    if int(row["year"]) > TRAIN_CUTOFF_YEAR:
        caveat = (
            "La fecha pronosticada cae fuera del período de entrenamiento (2013-"
            f"{TRAIN_CUTOFF_YEAR}). Los modelos de árboles no extrapolan tendencias más allá de lo "
            "visto: el factor 'año' deja de aportar información nueva y la predicción se apoya sobre "
            "todo en estacionalidad (mes, día de la semana) y el perfil histórico de la tienda."
        )

    return {
        "base_prediction": base_prediction,
        "top_features": contributions[:TOP_N],
        "interval_low": float(max(0.0, prediction - rmse)),
        "interval_high": float(prediction + rmse),
        "interval_basis": f"± error típico de validación (RMSE = {rmse:.2f} unidades)",
        "model_r2": r2,
        "caveat": caveat,
    }
