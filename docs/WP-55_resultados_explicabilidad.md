# WP-55 · Resultados — Explicabilidad real del sistema

**Fecha de ejecución:** 2026-08-06
**Resultado global:** ✅ **84/84 tests backend + 12/12 tests frontend**, verificado en vivo en las 3 pantallas contra la API real. Ninguna explicación restante es texto fijo — todas se recalculan por predicción.

---

## 1. Auditoría previa: qué era real y qué era genérico

Antes de escribir código se auditó cada pieza de "explicación" existente:

| Elemento | Estado encontrado |
|---|---|
| `"Confianza del modelo · alta"` (`PredictionResult.jsx:38`) | **String literal hardcodeado.** Ninguna rama de código calculaba un nivel variable; el propio comentario del archivo admitía que era una suposición de diseño, no un cálculo. |
| `FactorsList.jsx` (chips "Feriado", "12 unidades en promoción") | Presencia/ausencia de flags booleanos, sin magnitud ni dirección de impacto. |
| `ComparacionPage.jsx` | Ordenaba por predicción sin ninguna explicación adjunta. |
| `ContextoPage.jsx` / `HistoryChart.jsx` | Promedio/mediana/gráfico eran reales (contrato C13), pero sin lectura de qué tan común o extraordinaria era la desviación, ni de qué años se usaron. |

## 2. Decisión técnica: TreeSHAP nativo de LightGBM, no el paquete `shap`

Se pidió SHAP o Feature Importance. Se verificó cargando `models/model_final.joblib` en
vivo que el modelo servido es `sklearn.Pipeline(ColumnTransformer(OrdinalEncoder cat +
passthrough num), LGBMRegressor)`. El paquete `shap` **no está instalado**
(`ModuleNotFoundError` confirmado), pero `lightgbm==4.7.0` (ya pineado) expone
`Booster.predict(X, pred_contrib=True)`, que calcula el **mismo algoritmo TreeSHAP
exacto** de forma nativa — cero dependencias nuevas, valores idénticos en magnitud a
`shap.TreeExplainer`. Verificado por test (`test_wp55_explainability.py::test_1`):
`expected_value + Σ contribuciones == log_pred` con diferencia < 1e-6.

## 3. De log-espacio a "impacto %" honesto — y su ajuste de legibilidad

El target es `log1p(sales)`. Traducción usada: `impact_pct = (exp(contribución) − 1) × 100`
(exacta si el target fuera `log(x)`; error despreciable para ventas > 10 unidades).

**Hallazgo durante la verificación:** con un dataset de alta proporción de ceros (ver
WP-20), el baseline global (`expected_value`) es bajo (~20 unidades), así que features
como `family` pueden mostrar +2000% — matemáticamente correcto, pero ilegible. Se ajustó
`src/explain.py::_impact_clause()` para pasar a lenguaje multiplicativo ("multiplicó la
predicción por aproximadamente 24.5 veces") cuando el impacto supera ±150%/±60%, en vez
de mostrar un porcentaje de 4 dígitos.

## 4. Cambios por archivo

### Backend

| Archivo | Cambio |
|---|---|
| `scripts/build_historical_avg.py` | Agrega `std_sales, min_sales, max_sales, p10/p25/p75/p90/p95, year_min, year_max` a `historical_avg.parquet`; nueva tabla `historical_avg_month.parquet` (store×family×mes, mismo patrón que la de día-de-semana). Regenerado: 660 filas/15 cols, 27KB+42KB, < 1MB total. |
| `src/features.py` | `build_features()` ahora captura la descripción real del feriado/evento en `df.attrs["holiday_description"]` (antes se descartaba). Nuevos accesores `get_historical_context()`, `get_historical_avg_for_day_of_week()`, `get_historical_avg_for_month()`. `get_history()` extendido con `years_observed` + distribución real. |
| `src/explain.py` (**nuevo**) | `explain_prediction()`: TreeSHAP nativo → % de impacto → narrativa en español por feature, anclada en `historical_avg*.parquet` y en la descripción real del feriado. Nombres de feature resueltos en tiempo real desde `ColumnTransformer.transformers_` (no hardcodeados). |
| `src/predict.py` | `predict_one()` llama a `explain_prediction()` e incluye `explanation` en la respuesta. `predict_batch()` lo hereda sin cambios (ya reutiliza `predict_one()`). |
| `app/schemas.py` | Nuevos `FeatureContribution`, `PredictionExplanation` (contrato C16); `PredictResponse.explanation` (obligatorio); `HistoryResponse` extendido con `years_observed`, `std_sales`, `min_sales`, `max_sales`, `p10..p95`. |
| `app/api.py` | `/predict` y `/predict/batch` construyen `PredictionExplanation` desde el resultado de `predict_one()`/`predict_batch()`. |
| `models/model_card.md` | Nueva sección "Explicabilidad por predicción" documentando el método, la aproximación log→%, y que el intervalo es `± RMSE` (no un intervalo de confianza estadístico riguroso) — honestidad técnica explícita para el informe final. |

### Frontend

| Archivo | Cambio |
|---|---|
| `FactorsList.jsx` | Ya no traduce flags booleanos a chips. Renderiza `explanation.top_features[].narrative` como lista, con badge ▲/▼ + `impact_pct`. |
| `PredictionResult.jsx` | Retira el bloque "Confianza del modelo · alta". Muestra `interval_low–interval_high` (real, `± RMSE`) y `R²` real. |
| `ContextoPage.jsx` | Nuevo `percentileContext()` (ubica la predicción en p10/p25/mediana/p75/p90/p95 reales — responde "¿es común o extraordinario?"); antecedentes reales (mín/máx/n_obs/años); reutiliza `FactorsList` con la `explanation` de la misma predicción. |
| `HistoryChart.jsx` | Nuevo prop `avgSales`; tooltip muestra % vs. promedio por barra; caption inferior con el % real del día predicho y detección de estacionalidad semanal (diferencia entre día máximo/mínimo > 15%). |
| `ComparacionPage.jsx` | Nuevo `rowReason()`: compone una frase por tienda a partir de la posición real en el ranking + su propia desviación vs. histórico + el factor SHAP de mayor peso de ESA fila (ya venía en la respuesta de `/predict/batch`, no requirió endpoint nuevo). |
| `global.css` | Nuevas clases `.factor-narrative*`/`.context-explanation` (reutilizan tokens existentes `--mint`/`--clay`/`--hairline`, mismo lenguaje visual del proyecto — no se introdujo un sistema de diseño nuevo). |

## 5. Verificación en vivo — las 3 pantallas, contra la API real

**Predicción** (tienda 44, BEAUTY, 2017-09-01, promo 5 — el mismo escenario "41 unidades"
que reportaste): predicción real **42 unidades**, rango esperado **0–335** (`± RMSE
293.36`), R² 0.96, y 5 narrativas reales, la de mayor peso: *"La promoción activa (5
unidades) — el modelo multiplicó la predicción por aproximadamente 4.6 veces,
consistente con el patrón aprendido durante el entrenamiento."*

**Contexto** (tienda 1, GROCERY I, 2018-12-25): la predicción se ubica en *"el 10% más
bajo jamás registrado para esta combinación"* (percentil real, no una etiqueta fija);
antecedentes reales (mín 0, máx 9.065, 1.653 días, 2013–2017); gráfico con caption real
("los martes venden un 8% más... miércoles es el día de mayor demanda y domingo el de
menor"); y el mismo panel de explicación de Predicción, incluyendo el caveat de
extrapolación de año (fecha en 2018, fuera de 2013-2017).

**Comparación** (5 tiendas, EGGS, 2017-10-09): cada fila del ranking trae su propia
razón, ej.: *"Quito · Tienda 8 ocupa el primer lugar: vende un 7% menos que su propio
promedio histórico para esta fecha. La familia de producto (EGGS) es un factor
determinante: esta tienda vende en promedio 327.0 unidades/día de esta categoría
(histórico real, 1653 días observados) — el modelo multiplicó la predicción por
aproximadamente 5.7 veces."* — distinta en cada fila porque los datos que la alimentan
cambian fila por fila.

Sin errores de consola en ninguna de las 3 pantallas.

## 6. Regresión completa

```
pytest tests/ -q               → 84 passed, 1 warning in 3.72s   (74 previos + 10 nuevos
                                   de tests/test_wp55_explainability.py)
npx vitest run --run            → 2 test files, 12 tests, all passed (sin cambios — no
                                   se tocó ningún test existente, los componentes nuevos
                                   no tienen test directo mockeado)
```

Cobertura de los 10 tests nuevos: identidad TreeSHAP exacta, nombres de feature
alineados con el ancho real del `ColumnTransformer`, orden descendente por magnitud,
narrativas no genéricas, intervalo = `predicción ± RMSE` exacto, caveat de año solo
fuera de 2013-2017, narrativa de feriado cita la descripción real, contrato completo de
`/predict`, cada ítem de `/predict/batch` con su propia explicación, y `/history` con
distribución y años reales.

## 7. Definition of Done — verificación final

- [x] Ninguna explicación mostrada es texto fijo — todas se recalculan por predicción (verificado con 3 escenarios distintos que producen narrativas distintas).
- [x] Las contribuciones son TreeSHAP real (identidad matemática verificada por test), no una aproximación de conveniencia.
- [x] Cada narrativa cita un dato histórico real (promedio, percentil, descripción de feriado) o la magnitud/dirección real de SHAP — ninguna es una frase inventada.
- [x] El intervalo de confianza anterior ("alta", fijo) fue reemplazado por `± RMSE` real, declarado explícitamente como aproximación (no estadísticamente riguroso) en el propio payload y en `model_card.md`.
- [x] Contexto histórico responde a "¿es común o extraordinario?" con percentiles reales, no solo promedio/mediana.
- [x] Comparación multi-tienda entrega una razón fundamentada por fila, no solo un orden.
- [x] `pytest tests/` (84/84) y `npx vitest run` (12/12) terminan sin error.
- [x] Verificado en vivo con backend y frontend reales en las 3 pantallas, incluyendo el escenario original reportado por el usuario ("41 unidades").

**WP-55 · Explicabilidad real del sistema → ✅ COMPLETADO**
