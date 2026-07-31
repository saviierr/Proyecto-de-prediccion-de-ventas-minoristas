import sys
import os
import pathlib
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import src.predict as predict_module
from src.predict import load_model
from src.config import FEATURE_COLS, CATEGORICAL


@pytest.fixture(autouse=True)
def clear_model_cache():
    """
    load_model() usa @lru_cache(maxsize=1): cada test de este archivo manipula el
    estado de carga (ruta o contenido), así que el caché debe limpiarse antes y
    después de cada test para no contaminar al resto de la suite (que espera el
    modelo real cargado a través del lifespan de FastAPI).
    """
    load_model.cache_clear()
    yield
    load_model.cache_clear()


def test_1_load_model_success_matches_contract_c3():
    """DoD: el modelo y el pipeline se cargan correctamente y cumplen el contrato C3."""
    model_data = load_model()
    assert "model" in model_data
    assert "feature_cols" in model_data
    assert "categorical" in model_data
    assert model_data["feature_cols"] == FEATURE_COLS
    assert model_data["categorical"] == CATEGORICAL


def test_2_load_model_is_cached_singleton():
    """DoD: el modelo se carga una sola vez en memoria (lru_cache), no en cada predicción."""
    first = load_model()
    second = load_model()
    assert first is second


def test_3_load_model_raises_filenotfound_when_artifact_missing(monkeypatch):
    """DoD: si el artefacto .joblib no existe en disco, load_model() falla explícito, sin datos falsos."""
    fake_path = pathlib.Path("models/no_existe_model_final.joblib")
    monkeypatch.setattr(predict_module, "MODEL_PATH", fake_path)
    with pytest.raises(FileNotFoundError):
        load_model()


def test_4_load_model_raises_runtime_error_on_broken_feature_contract(monkeypatch):
    """
    DoD: si el artefacto cargado tiene un 'feature_cols' distinto al contrato C2
    vigente en src.config, load_model() rechaza el artefacto en vez de servir
    predicciones con un contrato desincronizado.
    """
    fake_model_data = {"feature_cols": ["columna_incorrecta"], "model": None}
    monkeypatch.setattr(predict_module.joblib, "load", lambda path: fake_model_data)
    with pytest.raises(RuntimeError):
        load_model()
