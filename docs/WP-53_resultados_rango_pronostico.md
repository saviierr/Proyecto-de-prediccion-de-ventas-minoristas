# WP-53 · Resultados — Corrección del rango de fechas de pronóstico (contrato C14)

**Fecha de ejecución:** 2026-08-06
**Resultado global:** ✅ **72/72 tests backend + 12/12 tests frontend**, verificado en vivo contra la API real (curl + navegador). El sistema ya no permite "predecir" fechas que el modelo vio durante el entrenamiento.

---

## 1. El bug reportado y su causa raíz

El usuario reportó una falla arquitectónica: el sistema evaluaba/predecía fechas pasadas en vez de proyectar exclusivamente a futuro. La causa raíz no estaba en el split de entrenamiento (`Preprocesamiento_y_muestreo.ipynb` ya hace `train ≤ 2017-07-15` / `valid 2017-07-16→2017-08-15`, sin `shuffle`, correcto) sino en la **capa de serving**: `src/config.py` publicaba `DATE_MIN = "2013-01-01"` como fecha mínima aceptada por `/predict`, `/predict/batch` y `/meta` — el inicio del dataset de entrenamiento, no el día siguiente al corte. Como el modelo final se reentrena con `X_full = concat(X_train, X_valid)` (todo `date ≤ 2017-08-15`), cualquier predicción en ese rango no era un pronóstico: era reconsultar un punto que el modelo ya memorizó.

## 2. Decisión de diseño (corrige el plan de remediación original)

El plan de remediación inicial proponía mover el gateo de fecha a `src/features.py::build_features()`. Al auditar los tests existentes antes de codear, se encontró que esa función se usa **directamente, sin pasar por la API**, para verificar paridad contra `data/processed/valid.parquet` (`tests/test_wp31_inference.py::test_7_feature_parity_against_valid_parquet`, con fechas de 2017-07-16 a 2017-08-10 — todas ≤ corte de entrenamiento **por diseño**, ese es el propósito del test). Gatear ahí habría roto esa verificación legítima.

**Corrección aplicada:** el gateo vive en el contrato público de la API (`app/schemas.py::PredictRequest.validate_date`), único punto por el que pasan las peticiones HTTP reales. `build_features()` conserva su rango amplio original (`DATE_MIN`/`DATE_MAX` sin cambios) — sigue siendo "hasta dónde hay datos de referencia", no "qué es válido pronosticar".

## 3. Cambios por archivo

| Archivo | Cambio |
|---|---|
| `src/config.py` | Nuevas constantes `TRAIN_CUTOFF_DATE` (2017-08-15), `FORECAST_ORIGIN` (2017-08-16), `FORECAST_HORIZON_OBSERVED` (2017-08-31), `FORECAST_HORIZON_EXTENDED` (= `DATE_MAX`). `DATE_MIN`/`DATE_MAX` originales intactos. |
| `app/schemas.py` | `PredictRequest.validate_date` rechaza `date ≤ TRAIN_CUTOFF_DATE` con mensaje explícito ("no es pronóstico"); nuevo campo `FeaturesUsed.is_extended_horizon`. |
| `app/api.py` | `/meta` publica `FORECAST_ORIGIN`/`FORECAST_HORIZON_EXTENDED` en vez de `DATE_MIN`/`DATE_MAX` — propaga la corrección a los 3 formularios del frontend sin tocarlos (ya leen `meta.date_min`/`meta.date_max`). |
| `src/predict.py` | `predict_one()` expone `is_extended_horizon` en `features_used`. |
| `frontend/.../FactorsList.jsx` | Aviso de "pronóstico extendido" cuando la fecha excede `FORECAST_HORIZON_OBSERVED` (mismo patrón que el aviso ya existente de `oil_is_fallback`). |
| `frontend/.../ContextoPage.jsx` | Hint del campo Fecha aclara que es la fecha a *pronosticar*, no la del histórico (que no depende de fecha). |
| `tests/test_wp41_meta_endpoint.py` | `test_5_date_range_matches_config` comparaba contra `DATE_MIN`/`DATE_MAX` (ya no es lo que `/meta` devuelve) → actualizado a `FORECAST_ORIGIN`/`FORECAST_HORIZON_EXTENDED`. |
| `tests/test_wp33_input_validation.py` | Nuevo `test_10_date_at_or_before_train_cutoff_rejected`, parametrizado sobre `2015-06-01` y `2017-08-15` (el corte mismo, caso límite). |

**Sin cambios (a propósito):** `src/features.py::build_features()`, todos los notebooks (el split temporal ya era correcto), `data/reference/*.parquet`.

## 4. Verificación en vivo

### 4.1 Contrato HTTP (curl, backend real en :8000)

```
GET /meta                                    → date_min=2017-08-16, date_max=2017-12-26
POST /predict {date: 2015-06-01, ...}        → 422 "Fecha 2015-06-01 es anterior o igual al
                                                 corte de entrenamiento del modelo (2017-08-15).
                                                 Este sistema solo proyecta ventas a futuro,
                                                 desde 2017-08-16."
POST /predict {date: 2017-12-01, ...}        → 200, prediction=1529.92,
                                                 features_used.oil_is_fallback=true,
                                                 features_used.is_extended_horizon=true
```

### 4.2 Navegador (frontend real contra backend real)

- `document.querySelector('input[type="date"]').min/max` en `/prediccion` → `"2017-08-16" / "2017-12-26"` (el datepicker físicamente no permite elegir una fecha del set de entrenamiento).
- Formulario enviado con tienda 44, GROCERY I, `2017-12-01` → resultado 200, panel "Qué está moviendo esta cifra" muestra **ambos** avisos encadenados: *"Precio de petróleo estimado (dato no disponible para esta fecha). Pronóstico extendido: más allá de la fecha con datos de petróleo observados, menor confianza."*
- Sidebar/footer ("Histórico:") actualizado a `2017-08-16 a 2017-12-26`.

## 5. Bugs encontrados

Ninguno nuevo fuera del propio bug reportado por el usuario (la causa raíz de la sección 1). El único ajuste de diseño fue el descrito en la sección 2, detectado durante la auditoría de tests previa a codear, no en tiempo de ejecución.

## 6. Regresión completa

```
pytest tests/ -q                → 72 passed, 1 warning in 5.56s   (70 previos + 2 de este WP:
                                    test_10 parametrizado en 2 casos, sustituye 1 test existente)
npx vitest run --run             → 2 test files, 12 tests, all passed (sin cambios — los tests de
                                    frontend usan strings de error 100% mockeados, no golpean el
                                    backend real, así que no rompieron)
```

## 7. Definition of Done — verificación final

- [x] `GET /meta` devuelve `date_min = "2017-08-16"` (día siguiente al corte de entrenamiento real), no el inicio del dataset histórico.
- [x] `POST /predict`/`POST /predict/batch` rechazan con 422 cualquier fecha `≤ 2017-08-15`, con mensaje en español explicando el porqué (corte de entrenamiento, no un "fuera de rango" genérico).
- [x] Los 3 formularios del frontend (Predicción, Comparación, Contexto) heredan el rango corregido sin cambios de código propio — solo vía `/meta`.
- [x] `build_features()` y la verificación de paridad contra `valid.parquet` (WP-31) siguen funcionando sin modificación — el gateo no vive ahí.
- [x] El horizonte extendido (> 2017-08-31, con fallback de petróleo) sigue soportado y ahora está etiquetado explícitamente en la UI (`is_extended_horizon`), no oculto.
- [x] `pytest tests/` (72/72) y `npx vitest run` (12/12) terminan sin error.
- [x] Verificado en vivo con backend y frontend reales, no solo con tests.

**WP-53 · Corrección del rango de fechas de pronóstico → ✅ COMPLETADO**
