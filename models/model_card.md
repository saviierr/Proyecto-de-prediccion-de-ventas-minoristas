# Model Card — Predicción de Ventas Corporación Favorita

## Identificación
- **Nombre del modelo:** Predictor de Ventas Minoristas — Corporación Favorita
- **Versión:** 1.0.0
- **Fecha de entrenamiento:** 2026-07-28
- **Algoritmo:** LightGBM (LGBMRegressor)
- **Artefacto:** `models/model_final.joblib` (1.20 MB)

## Descripción
Modelo de regresión que predice el volumen diario de ventas (`sales`) de una familia
de productos en una sucursal específica de Corporación Favorita. El modelo se entrena
sobre `log1p(sales)` y las predicciones se revierten a la escala real con `expm1`.

## Variables de entrada (FEATURE_COLS — contrato C2, 17 features)
store_nbr, family, city, state, type, cluster, onpromotion, dcoilwtico, is_holiday, is_event, year, month, quarter, day_of_week, day_of_year, is_weekend, week_of_month

- **Categóricas:** family, city, state, type
- **Numéricas:** store_nbr, cluster, onpromotion, dcoilwtico, is_holiday, is_event, year, month, quarter, day_of_week, day_of_year, is_weekend, week_of_month

## Variable objetivo
- `sales`: volumen diario de ventas de una familia de productos en una tienda.
- Transformación aplicada en entrenamiento: **log1p** (revertida con expm1 al servir).

## Dataset utilizado
- **Fuente:** Kaggle — Store Sales Time Series Forecasting (Corporación Favorita).
- **Volumen base:** 3.000.888 registros históricos procesados por el pipeline ETL
  (arquitectura Medallion: Bronze → Silver → Gold).
- **Muestreo:** Aplicado — 20 tiendas completas estratificadas por cluster (seed=42).
- **Split temporal:** entrenamiento ≤ 2017-07-15 · validación 2017-07-16 → 2017-08-15.
- **Modelo final:** reentrenado sobre train + valid (1,111,440 filas) para aprovechar
  el histórico más reciente.

## Métricas finales (validación, escala real de ventas)
| Métrica | Valor |
|---|---|
| RMSE | 293.3605 |
| MAE  | 88.0558 |
| R²   | 0.9568 |

*Métricas calculadas sobre el conjunto de validación temporal (sin fuga de información),
comparadas favorablemente contra un baseline de media histórica por tienda+familia.*

## Casos de uso previstos
- **Gerente de sucursal:** ajustar el pedido de reabastecimiento diario por familia.
- **Analista de logística:** comparar demanda esperada entre sucursales y redistribuir stock.
- **Jefe de compras:** proyectar volúmenes de compra agregados y simular efecto de promociones.

## Limitaciones conocidas
- **Tiendas nuevas o de baja frecuencia:** el modelo puede subestimar su demanda por
  su escasa representación en el histórico (ver análisis de sesgo, WP-12). No usar como
  única fuente de decisión para sucursales recién incorporadas.
- **Alta proporción de ceros:** muchas combinaciones tienda-familia-día no registran venta;
  el modelo aprende a predecir el cero, pero esto puede afectar la precisión en familias
  de rotación muy baja.
- **Horizonte y contexto temporal:** entrenado con datos hasta 2017; su desempeño puede
  degradarse ante cambios estructurales de mercado no presentes en el histórico.
- **Variables excluidas:** `transactions` se excluyó por fuga de información (no se conoce
  al momento de predecir); el modelo no la usa.
- **Correlaciones vs. causalidad:** las relaciones aprendidas (p. ej. con `dcoilwtico`)
  son asociaciones, no relaciones causales.

## Explicabilidad por predicción (WP-55)

Cada predicción servida por la API viene acompañada de una descomposición real por
característica (contrato C16), no de un texto fijo:

- **Método:** TreeSHAP nativo de LightGBM (`Booster.predict(..., pred_contrib=True)`),
  el mismo algoritmo exacto que usa `shap.TreeExplainer` para modelos de árboles — sin
  depender del paquete `shap` (no instalado en este proyecto; LightGBM ya lo expone de
  forma nativa). Identidad verificada por test: `expected_value + Σ contribuciones ==
  log_pred` con una diferencia < 1e-6.
- **Traducción log→%:** el target es `log1p(sales)`, así que las contribuciones SHAP
  viven en espacio logarítmico. Se traducen a un "impacto %" con la aproximación
  multiplicativa estándar `impact_pct = (exp(contribución) − 1) × 100`. Es exacta si el
  target fuera `log(x)` puro; el error introducido por el `+1` de `log1p` es despreciable
  para ventas > 10 unidades, pero no es una identidad matemática perfecta — se documenta
  aquí para que quede explícito en el informe final.
- **Rango esperado (`interval_low`/`interval_high`):** `predicción ± RMSE de validación`
  (293.36 unidades, tabla de arriba). **No es un intervalo de confianza estadístico
  riguroso** (asumiría residuos con varianza constante y aproximadamente normales, lo
  cual no se verificó formalmente) — es una aproximación honesta y declarada como tal en
  la propia respuesta de la API (`interval_basis`), reemplazando la etiqueta anterior
  "Confianza del modelo · alta", que era un string fijo que no variaba con la predicción.
- **Narrativas de negocio:** cada característica del top 5 por magnitud se traduce a una
  frase en español anclada en datos históricos reales (`data/reference/historical_avg*.parquet`,
  descripción real del feriado desde `holidays_resolved.parquet`) — nunca un texto genérico
  desconectado del resultado. Ver `src/explain.py`.
- **Extrapolación por año:** los modelos de árboles no extrapolan tendencias más allá del
  rango de valores vistos en entrenamiento (`year` ∈ [2013, 2017]). Para fechas con
  `year > 2017`, la API expone `explanation.caveat` advirtiendo que ese factor pesa menos
  de lo esperable y que la predicción se apoya sobre todo en estacionalidad (mes, día de
  semana) y el perfil histórico de la tienda, no en una proyección de tendencia año a año.

## Reproducibilidad
- **Semilla:** 42 en todo el pipeline.
- **Preprocesamiento:** embebido en el pipeline serializado (OrdinalEncoder para
  categóricas + passthrough numérico), garantizando misma transformación en entrenamiento
  e inferencia.
- **Inferencia:** cargar `model_final.joblib`, pasar las 17 features crudas, revertir con
  `expm1`. Ver función `predecir()` en el notebook.
