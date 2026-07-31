# WP-33 · Resultados de las pruebas del backend

**Fecha de ejecución:** 2026-07-30
**Comando ejecutado:** `pytest tests/ -v --tb=short --cov=app --cov=src --cov-report=term-missing`
**Entorno:** Python 3.13.5, pytest 8.3.4, pytest-cov 7.1.0, Windows 11
**Resultado global:** ✅ **57/57 tests pasados, 0 fallos, 98% de cobertura en `app/` y `src/`**

---

## 1. Resumen ejecutivo

| Métrica | Valor |
|---|---|
| Tests totales | 57 |
| Pasados | 57 |
| Fallidos | 0 |
| Cobertura `app/` + `src/` | 98% (254 líneas, 5 sin cubrir) |
| Bugs encontrados en el backend | 0 |
| Archivos de test nuevos (WP-33) | 5 |
| Tests heredados de WP-30/31/32 (regresión) | 17/17 siguen pasando |

**Conclusión:** el backend cumple el checklist de WP-33. No se encontraron defectos bloqueantes ni menores en `app/api.py`, `app/schemas.py`, `src/features.py` ni `src/predict.py`. Queda listo para ser consumido por el frontend del Sprint 4.

---

## 2. Cobertura por checklist original de WP-33

| Requisito | Tests que lo cubren | Estado |
|---|---|---|
| `GET /health` responde correctamente | `test_wp30_smoke.py::test_2_health`, `test_wp31_inference.py::test_1_*`, `test_wp33_error_handling.py::test_1_*` (caso sano y degradado) | ✅ |
| `POST /predict` devuelve una predicción válida | `test_wp30_smoke.py::test_3_*`, `test_wp31_inference.py::test_2_*`, `test_wp33_http_contract.py::test_6_*` (shape completo contra el schema Pydantic) | ✅ |
| Validación de entradas incorrectas | `test_wp33_input_validation.py` (9 casos: negativos, campos faltantes, tipos incorrectos, fecha malformada, JSON malformado, content-type incorrecto, batch >10, batch vacío, campos extra) | ✅ |
| Manejo adecuado de errores | `test_wp33_error_handling.py` (9 casos: degradado, 503, 500 controlado en `/predict` y `/predict/batch`, fallo de arranque, `FeatureError` directo) | ✅ |
| Respuestas HTTP con los códigos esperados | `test_wp33_http_contract.py` (200, 404, 405, 422 explícitos) + `test_wp33_error_handling.py` (500, 503) | ✅ |
| Modelo y pipeline se cargan correctamente | `test_wp33_model_loading.py` (4 casos: carga exitosa contra contrato C3, singleton de `lru_cache`, `FileNotFoundError`, `RuntimeError` por contrato roto) | ✅ |

**Adicional a lo solicitado:** se agregó `test_wp33_feature_engineering.py` (8 casos) para validar la lógica de derivación de `is_holiday`, `is_event` y el fallback de `dcoilwtico` contra datos reales de `data/reference/holidays_resolved.parquet` y `oil_calendar.parquet` — es la lógica que más impacto tiene en la corrección de la predicción y no tenía ningún test dedicado antes de este WP.

---

## 3. Bugs encontrados y corregidos

**Ninguno.** El backend ya estaba correctamente implementado (WP-40 a WP-32 se ejecutaron con calidad). Las ~40 pruebas nuevas, incluyendo casos adversariales (payloads malformados, fallos simulados del pipeline, artefacto de modelo ausente, contrato de features roto), no encontraron defectos. No hubo commits de corrección de código fuente asociados a este WP.

---

## 4. Observaciones no bloqueantes (para referencia futura, no acción requerida)

1. **`app/api.py` líneas 81, 184, 240 (código defensivo no alcanzable hoy):** el manejador de excepción `feature_error_handler` y los `except FeatureError: raise e` en `/predict` y `/predict/batch` nunca se ejecutan en la práctica, porque los `field_validator` de `app/schemas.py` (store/family/date) ya rechazan esas mismas condiciones con un 422 de Pydantic *antes* de que la request llegue a `build_features()`. Es una capa de defensa en profundidad válida (protege si en el futuro se llama a `predict_one()` desde otro punto de entrada que no pase por Pydantic), no un bug. No requiere cambios.
2. **`src/features.py` líneas 129-130 (`build_features_batch`, sin uso):** esta función no la invoca `app/api.py` ni `src/predict.py` — `predict_batch()` en `src/predict.py` itera llamando a `build_features()` una fila a la vez. Es código muerto de bajo riesgo; se deja fuera del alcance de WP-33 (no es responsabilidad de "pruebas" eliminar código, y no rompe nada).
3. **Decisión de contrato documentada — batch vacío:** `POST /predict/batch` con `{"items": []}` devuelve `200` con `[]` (no un error), porque `PredictBatchRequest.items` no define `min_length`. Se fija como comportamiento esperado en `test_wp33_input_validation.py::test_8_*`.
4. **Decisión de contrato documentada — campos extra:** `PredictRequest` no define `extra="forbid"`, por lo que Pydantic v2 ignora silenciosamente campos no declarados en el payload (comportamiento por defecto). Se fija en `test_wp33_input_validation.py::test_9_*`.

---

## 5. Detalle de cobertura por archivo

```
Name              Stmts   Miss  Cover   Missing
-----------------------------------------------
app\__init__.py       0      0   100%
app\api.py           56      3    95%   81, 184, 240
app\schemas.py       58      0   100%
src\__init__.py       0      0   100%
src\config.py         28      0   100%
src\features.py       81      2    98%   129-130
src\predict.py        31      0   100%
-----------------------------------------------
TOTAL                254      5    98%
```

Las líneas sin cubrir corresponden a las observaciones 1 y 2 de la sección 4 (código defensivo inalcanzable y función sin uso), no a rutas de negocio sin probar.

---

## 6. Salida completa de `pytest -v`

```
============================= test session starts =============================
platform win32 -- Python 3.13.5, pytest-8.3.4, pluggy-1.5.0 -- C:\Users\savie\anaconda3\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\savie\OneDrive\Documentos\6to Ciclo\BigData\Proyecto\GitHub-Proyecto
plugins: anyio-4.7.0, cov-7.1.0
collecting ... collected 57 items

tests/test_wp30_smoke.py::test_1_app_starts PASSED                       [  1%]
tests/test_wp30_smoke.py::test_2_health PASSED                           [  3%]
tests/test_wp30_smoke.py::test_3_predict_success PASSED                  [  5%]
tests/test_wp30_smoke.py::test_4_predict_invalid_store PASSED            [  7%]
tests/test_wp30_smoke.py::test_5_predict_invalid_date PASSED             [  8%]
tests/test_wp30_smoke.py::test_6_parity_features PASSED                  [ 10%]
tests/test_wp31_inference.py::test_1_health_and_model_loaded PASSED      [ 12%]
tests/test_wp31_inference.py::test_2_predict_single_item PASSED          [ 14%]
tests/test_wp31_inference.py::test_3_predict_batch PASSED                [ 15%]
tests/test_wp31_inference.py::test_4_invalid_family_error_422 PASSED     [ 17%]
tests/test_wp31_inference.py::test_5_invalid_store_error_422 PASSED      [ 19%]
tests/test_wp31_inference.py::test_6_invalid_date_error_422 PASSED       [ 21%]
tests/test_wp31_inference.py::test_7_feature_parity_against_valid_parquet PASSED [ 22%]
tests/test_wp32_openapi.py::test_1_swagger_docs_available PASSED         [ 24%]
tests/test_wp32_openapi.py::test_2_redoc_available PASSED                [ 26%]
tests/test_wp32_openapi.py::test_3_root_redirects_to_docs PASSED         [ 28%]
tests/test_wp32_openapi.py::test_4_openapi_schema_structure PASSED       [ 29%]
tests/test_wp33_error_handling.py::test_1_health_reports_degraded_when_model_not_loaded PASSED [ 31%]
tests/test_wp33_error_handling.py::test_2_predict_returns_503_when_model_not_loaded PASSED [ 33%]
tests/test_wp33_error_handling.py::test_3_predict_batch_returns_503_when_model_not_loaded PASSED [ 35%]
tests/test_wp33_error_handling.py::test_4_predict_returns_500_on_unexpected_internal_error PASSED [ 36%]
tests/test_wp33_error_handling.py::test_5_date_out_of_range_error_direct PASSED [ 38%]
tests/test_wp33_error_handling.py::test_6_unknown_store_error_direct PASSED [ 40%]
tests/test_wp33_error_handling.py::test_7_unknown_family_error_direct PASSED [ 42%]
tests/test_wp33_error_handling.py::test_8_app_survives_when_model_fails_to_load_at_startup PASSED [ 43%]
tests/test_wp33_error_handling.py::test_9_predict_batch_returns_500_on_unexpected_internal_error PASSED [ 45%]
tests/test_wp33_feature_engineering.py::test_1_national_holiday_sets_is_holiday PASSED [ 47%]
tests/test_wp33_feature_engineering.py::test_2_regional_holiday_matches_store_state PASSED [ 49%]
tests/test_wp33_feature_engineering.py::test_3_regional_holiday_does_not_affect_other_states PASSED [ 50%]
tests/test_wp33_feature_engineering.py::test_4_regional_holiday_second_case_santa_elena PASSED [ 52%]
tests/test_wp33_feature_engineering.py::test_5_national_event_sets_is_event_not_is_holiday PASSED [ 54%]
tests/test_wp33_feature_engineering.py::test_6_regular_day_has_no_holiday_or_event PASSED [ 56%]
tests/test_wp33_feature_engineering.py::test_7_oil_price_uses_fallback_for_dates_beyond_known_series PASSED [ 57%]
tests/test_wp33_feature_engineering.py::test_8_oil_price_does_not_use_fallback_within_known_series PASSED [ 59%]
tests/test_wp33_http_contract.py::test_1_unknown_route_returns_404 PASSED [ 61%]
tests/test_wp33_http_contract.py::test_2_get_on_predict_returns_405 PASSED [ 63%]
tests/test_wp33_http_contract.py::test_3_delete_on_health_returns_405 PASSED [ 64%]
tests/test_wp33_http_contract.py::test_4_predict_response_content_type_is_json PASSED [ 66%]
tests/test_wp33_http_contract.py::test_5_predict_batch_response_content_type_is_json PASSED [ 68%]
tests/test_wp33_http_contract.py::test_6_predict_response_matches_full_schema PASSED [ 70%]
tests/test_wp33_http_contract.py::test_7_validation_error_response_has_detail_field PASSED [ 71%]
tests/test_wp33_input_validation.py::test_1_negative_onpromotion_rejected PASSED [ 73%]
tests/test_wp33_input_validation.py::test_2_missing_required_field[date] PASSED [ 75%]
tests/test_wp33_input_validation.py::test_2_missing_required_field[store_nbr] PASSED [ 77%]
tests/test_wp33_input_validation.py::test_2_missing_required_field[family] PASSED [ 78%]
tests/test_wp33_input_validation.py::test_2_missing_required_field[onpromotion] PASSED [ 80%]
tests/test_wp33_input_validation.py::test_3_store_nbr_wrong_type PASSED  [ 82%]
tests/test_wp33_input_validation.py::test_4_date_wrong_format PASSED     [ 84%]
tests/test_wp33_input_validation.py::test_5_malformed_json_body PASSED   [ 85%]
tests/test_wp33_input_validation.py::test_6_wrong_content_type_form_data PASSED [ 87%]
tests/test_wp33_input_validation.py::test_7_batch_exceeds_max_items PASSED [ 89%]
tests/test_wp33_input_validation.py::test_8_batch_empty_list_returns_empty_result PASSED [ 91%]
tests/test_wp33_input_validation.py::test_9_extra_unknown_fields_are_ignored PASSED [ 92%]
tests/test_wp33_model_loading.py::test_1_load_model_success_matches_contract_c3 PASSED [ 94%]
tests/test_wp33_model_loading.py::test_2_load_model_is_cached_singleton PASSED [ 96%]
tests/test_wp33_model_loading.py::test_3_load_model_raises_filenotfound_when_artifact_missing PASSED [ 98%]
tests/test_wp33_model_loading.py::test_4_load_model_raises_runtime_error_on_broken_feature_contract PASSED [100%]

============================== warnings summary ===============================
..\..\..\..\..\..\anaconda3\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\savie\anaconda3\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=============================== tests coverage ================================
_______________ coverage: platform win32, python 3.13.5-final-0 _______________

Name              Stmts   Miss  Cover   Missing
-----------------------------------------------
app\__init__.py       0      0   100%
app\api.py           56      3    95%   81, 184, 240
app\schemas.py       58      0   100%
src\__init__.py       0      0   100%
src\config.py         28      0   100%
src\features.py       81      2    98%   129-130
src\predict.py        31      0   100%
-----------------------------------------------
TOTAL                254      5    98%
======================== 57 passed, 1 warning in 4.98s ========================
```

---

## 7. Definition of Done — verificación final

- [x] `GET /health` responde correctamente (sano y degradado).
- [x] `POST /predict` devuelve una predicción válida.
- [x] Validación de entradas incorrectas (9 casos distintos).
- [x] Manejo adecuado de errores (9 casos: 500, 503, arranque fallido, `FeatureError`).
- [x] Respuestas HTTP con los códigos esperados (200, 404, 405, 422, 500, 503 verificados explícitamente).
- [x] Verificación de que el modelo y el pipeline se cargan correctamente (4 tests unitarios de `load_model()`).
- [x] Todas las pruebas críticas pasan satisfactoriamente (57/57).
- [x] No existen errores bloqueantes en la API.
- [x] El backend queda listo para ser consumido por el frontend del Sprint 4.

**WP-33 · Pruebas del backend → ✅ COMPLETADO**
