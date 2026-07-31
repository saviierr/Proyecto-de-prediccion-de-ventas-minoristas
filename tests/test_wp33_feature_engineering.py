import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.features import build_features

# Todas las fechas usadas aquí son reales, tomadas de data/reference/holidays_resolved.parquet
# (regla dura del plan maestro: no se inventan datos de negocio).

def test_1_national_holiday_sets_is_holiday():
    """DoD: un feriado Nacional (2013-01-01, Ecuador) marca is_holiday=1 para cualquier tienda."""
    df = build_features("2013-01-01", 44, "GROCERY I", 0)
    assert df.iloc[0]["is_holiday"] == 1
    assert df.iloc[0]["is_event"] == 0

def test_2_regional_holiday_matches_store_state():
    """DoD: un feriado Regional (2017-04-01, Cotopaxi) marca is_holiday=1 solo si la tienda pertenece a esa provincia (tienda 12, Latacunga/Cotopaxi)."""
    df = build_features("2017-04-01", 12, "GROCERY I", 0)
    assert df.iloc[0]["state"] == "Cotopaxi"
    assert df.iloc[0]["is_holiday"] == 1

def test_3_regional_holiday_does_not_affect_other_states():
    """DoD: el mismo feriado Regional de Cotopaxi NO debe activar is_holiday en una tienda de otra provincia (44, Pichincha)."""
    df = build_features("2017-04-01", 44, "GROCERY I", 0)
    assert df.iloc[0]["state"] == "Pichincha"
    assert df.iloc[0]["is_holiday"] == 0

def test_4_regional_holiday_second_case_santa_elena():
    """DoD: segundo caso Regional (2017-11-07, Santa Elena) confirma el patrón con otra provincia (tienda 25, Salinas)."""
    df = build_features("2017-11-07", 25, "GROCERY I", 0)
    assert df.iloc[0]["state"] == "Santa Elena"
    assert df.iloc[0]["is_holiday"] == 1

def test_5_national_event_sets_is_event_not_is_holiday():
    """DoD: un Evento Nacional (2013-05-12, Mundial/terremoto tipo Event) marca is_event=1 sin marcar is_holiday."""
    df = build_features("2013-05-12", 44, "GROCERY I", 0)
    assert df.iloc[0]["is_event"] == 1
    assert df.iloc[0]["is_holiday"] == 0

def test_6_regular_day_has_no_holiday_or_event():
    """DoD: un día laboral cualquiera sin coincidencia en holidays_resolved.parquet deja ambos flags en 0."""
    df = build_features("2017-08-16", 44, "GROCERY I", 0)
    assert df.iloc[0]["is_holiday"] == 0
    assert df.iloc[0]["is_event"] == 0

def test_7_oil_price_uses_fallback_for_dates_beyond_known_series():
    """
    DoD: fechas posteriores al último dato conocido de petróleo (2017-08-31, límite
    real de oil_calendar.parquet) usan el último precio conocido como respaldo, y
    el backend lo expone vía features_used.oil_is_fallback (contrato C4).
    """
    df = build_features("2017-12-01", 44, "GROCERY I", 0)
    assert df.attrs["oil_is_fallback"] is True

def test_8_oil_price_does_not_use_fallback_within_known_series():
    """DoD: fechas dentro del rango real de oil_calendar.parquet NO activan el fallback."""
    df = build_features("2017-08-16", 44, "GROCERY I", 0)
    assert df.attrs["oil_is_fallback"] is False
