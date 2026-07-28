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

## Reproducibilidad
- **Semilla:** 42 en todo el pipeline.
- **Preprocesamiento:** embebido en el pipeline serializado (OrdinalEncoder para
  categóricas + passthrough numérico), garantizando misma transformación en entrenamiento
  e inferencia.
- **Inferencia:** cargar `model_final.joblib`, pasar las 17 features crudas, revertir con
  `expm1`. Ver función `predecir()` en el notebook.
