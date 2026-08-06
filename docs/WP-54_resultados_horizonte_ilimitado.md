# WP-54 · Resultados — Horizonte de pronóstico sin tope de negocio (corrige WP-53)

**Fecha de ejecución:** 2026-08-06
**Resultado global:** ✅ **74/74 tests backend + 12/12 tests frontend**, verificado en vivo contra la API real (curl + navegador). El sistema ahora pronostica cualquier fecha futura razonable, no solo hasta 2017-12-26.

---

## 1. El bug que sobrevivió a WP-53

WP-53 corrigió el piso (`DATE_MIN`) para que el sistema dejara de "predecir" fechas ya vistas en entrenamiento, pero dejó intacto el techo (`DATE_MAX = "2017-12-26"`), heredado directamente de la cobertura de `holidays_resolved.parquet`. El usuario reportó que eso seguía siendo incorrecto: la interfaz mostraba *"Entre 2017-08-16 y 2017-12-26"*, y una fecha como `2018-08-09` — claramente futura, claramente fuera del dataset — era rechazada. El sistema seguía comportándose como una herramienta acotada al período del dataset, no como un pronosticador real.

**Causa raíz técnica:** `DATE_MAX` en `src/config.py` cumplía dos roles a la vez sin que nadie lo hubiera decidido así: (a) techo de cobertura interna de `build_features()`, y (b) techo de negocio expuesto en `/meta` y en la UI. Nunca fue una decisión de producto — era, literalmente, la última fecha con una fila en `holidays_resolved.parquet`.

## 2. Verificación de que un techo amplio no rompe nada

Antes de tocar el valor, se verificó la cobertura real de cada tabla de referencia:

```
holidays_resolved.parquet:  2012-03-02 → 2017-12-26
oil_calendar.parquet:       2013-01-01 → 2017-08-31
train.parquet (split ≤ 07-15): 2013-01-01 → 2017-07-15
```

- **Petróleo:** `build_features()` ya tenía fallback para `ts > 2017-08-31` (usa el último precio conocido) — funciona para *cualquier* fecha futura, sin límite, desde antes de este WP.
- **Feriados:** si no hay fila para la fecha (`day_holidays.empty`), `is_holiday`/`is_event` quedan en 0 por diseño — degrada con gracia, no lanza excepción. No hay razón técnica para atar `DATE_MAX` a `2017-12-26`.
- **Límite real:** el único límite genuino es que `pandas.Timestamp` no representa fechas más allá de ~2262. Se fijó `DATE_MAX = "2100-12-31"` como techo técnico de seguridad — no una fecha de negocio, solo una defensa contra entradas absurdas.

## 3. Cambios por archivo

| Archivo | Cambio |
|---|---|
| `src/config.py` | `DATE_MAX`: `"2017-12-26"` → `"2100-12-31"` (techo técnico, no de negocio). Comentarios reescritos para dejar explícito que ya no representa cobertura de datos. |
| `app/schemas.py` | Mensaje de `validate_date` para el techo ya no dice "fuera de rango" a secas — aclara que es un límite técnico, no de negocio. `MetaResponse` gana `training_data_start`/`training_data_end` (= `DATE_MIN`/`TRAIN_CUTOFF_DATE`), separados de `date_min`/`date_max`. |
| `app/api.py` | `/meta` ahora también devuelve `training_data_start`/`training_data_end`. Docstring de `/predict` deja de citar el `2017-12-26` literal. |
| `frontend/.../Sidebar.jsx` | El pie ya no muestra `date_min a date_max` (que ahora sería "2017-08-16 a 2100-12-31", confuso). Muestra **"Datos de entrenamiento: 2013–2017"**, construido desde `training_data_start`/`training_data_end`. |
| `frontend/.../PredictionForm.jsx`, `ComparacionPage.jsx`, `ContextoPage.jsx` | El hint del campo Fecha deja de mostrar el techo (`"Entre X y Y"`) — ahora dice **"Cualquier fecha futura, desde {date_min}"**. El atributo HTML `max` del `<input type="date">` se mantiene apuntando al techo técnico (2100-12-31): red de seguridad silenciosa, invisible para el usuario, no una restricción comunicada como si fuera real. |
| `tests/test_wp30_smoke.py`, `test_wp31_inference.py`, `test_wp33_error_handling.py` | Las 3 pruebas de "fecha inválida" usaban fechas (2026, 2030) que **ya son válidas** bajo la nueva regla — se movieron a `2150-01-01` (más allá del techo técnico) para seguir probando la rama de rechazo real. |
| `tests/test_wp30_smoke.py` | Nuevo `test_6_predict_genuine_future_date_beyond_training_succeeds`: `2018-08-09` (el ejemplo exacto del usuario) debe devolver 200. |
| `tests/test_wp41_meta_endpoint.py` | Nuevo `test_7_training_period_is_informational_not_a_forecast_limit`: confirma que `training_data_end` ≠ `date_max` — es decir, que el período de entrenamiento mostrado en la UI nunca vuelve a limitar el input. |

**Sin cambios:** el gateo del piso (`TRAIN_CUTOFF_DATE`/`FORECAST_ORIGIN` de WP-53) — sigue siendo correcto y es justo lo que el usuario pidió mantener ("fecha posterior al período de entrenamiento"). `build_features()` sigue sin gateo de negocio, solo cobertura técnica.

## 4. Verificación en vivo

### 4.1 Contrato HTTP (curl, backend real en :8000)

```
GET /meta → date_min=2017-08-16, date_max=2100-12-31,
            training_data_start=2013-01-01, training_data_end=2017-08-15

POST /predict {date: 2018-08-09, ...}  → 200, prediction=1546.99,
                                           is_extended_horizon=true (petróleo estimado)

POST /predict {date: 2015-06-01, ...}  → 422 "es anterior o igual al corte de
                                           entrenamiento del modelo (2017-08-15)"

POST /predict {date: 2150-01-01, ...}  → 422 "Límite técnico de seguridad: 2100-12-31
                                           (no es una restricción de negocio...)"
```

### 4.2 Navegador (frontend real contra backend real)

- Campo Fecha en `/prediccion`: hint = *"Cualquier fecha futura, desde 2017-08-16"* (ya no menciona 2017-12-26).
- Pie de página (sidebar, las 4 pantallas): *"Datos de entrenamiento: 2013–2017"* (antes: "Histórico: 2017-08-16 a 2017-12-26").
- Formulario enviado con tienda 44, GROCERY I, **2018-08-09** (fecha exacta del reporte del usuario) → **200**, resultado *"1.547 unidades · 09 ago 2018"*, con el aviso *"Pronóstico extendido: más allá de la fecha con datos de petróleo observados, menor confianza."* visible y correcto.

## 5. Caveat de honestidad técnica (no bloqueante, documentado)

Los modelos de árboles (LightGBM/RandomForest) no extrapolan más allá de los splits vistos en entrenamiento: para `year` muy lejano al rango 2013–2017, el árbol satura en la hoja del split máximo — la predicción deja de moverse por el año en sí y depende solo de estacionalidad (mes, día de semana, etc.). Esto es una limitación real del algoritmo, no un bug del sistema, y no justifica bloquear al usuario (el propio pedido explícito fue "no debe limitar"). Queda como nota para el informe final / model card, no como código nuevo.

## 6. Regresión completa

```
pytest tests/ -q                → 74 passed, 1 warning in 4.16s   (72 previos + 2 de este WP)
npx vitest run --run             → 2 test files, 12 tests, all passed (sin cambios —
                                    los tests de frontend no golpean el backend real)
```

## 7. Definition of Done — verificación final

- [x] El sistema acepta cualquier fecha futura razonable (verificado con el ejemplo exacto del usuario: 2018-08-09 → 200).
- [x] El piso de WP-53 (fecha posterior al corte de entrenamiento) se mantiene intacto.
- [x] La UI ya no muestra un rango que sugiera un límite de negocio inexistente; el período de entrenamiento se muestra como contexto separado ("Datos de entrenamiento: 2013–2017").
- [x] El backend nunca consulta ventas reales para la fecha pronosticada — `predict_one()` siempre corre `model.predict()`; `/history` es un agregado independiente de la fecha, confirmado sin cambios en este WP.
- [x] Persiste un techo técnico (año 2100) solo para evitar fechas absurdas que rompan `pandas.Timestamp` — no comunicado al usuario como restricción.
- [x] `pytest tests/` (74/74) y `npx vitest run` (12/12) terminan sin error.
- [x] Verificado en vivo con backend y frontend reales, incluyendo la fecha exacta reportada por el usuario.

**WP-54 · Horizonte de pronóstico sin tope de negocio → ✅ COMPLETADO**
