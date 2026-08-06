import { get, post } from "./client.js";

/**
 * GET /meta — contrato C11 (WP-41). Única fuente de tiendas/familias/rango de
 * fechas válidos; el formulario NO debe hardcodear estas listas.
 * @returns {Promise<{trained_stores: Array<{store_nbr: number, city: string, state: string}>,
 *   trained_families: string[], date_min: string, date_max: string,
 *   training_data_start: string, training_data_end: string}>}
 * date_min/date_max acotan lo que /predict acepta (date_min = día siguiente al corte de
 * entrenamiento; date_max es un techo técnico, no de negocio). training_data_start/end son
 * solo contexto informativo del período de entrenamiento — no deben usarse para limitar el
 * datepicker (WP-54).
 */
export function getMeta() {
  return get("/meta");
}

/**
 * GET /health — contrato C4.
 * @returns {Promise<{status: string, model_loaded: boolean, model_version: ?string,
 *   algorithm: ?string, trained_at: ?string, n_features: ?number,
 *   reference_tables: Record<string, boolean>}>}
 */
export function getHealth() {
  return get("/health");
}

/**
 * POST /predict — contrato C4.
 * @param {{date: string, store_nbr: number, family: string, onpromotion: number}} payload
 * @returns {Promise<{prediction: number, unit: string, model_version: string, features_used: object}>}
 */
export function predictOne(payload) {
  return post("/predict", payload);
}

/**
 * POST /predict/batch — contrato C4 (máximo 10 ítems).
 * @param {Array<{date: string, store_nbr: number, family: string, onpromotion: number}>} items
 * @returns {Promise<Array<object>>}
 */
export function predictBatch(items) {
  return post("/predict/batch", { items });
}

/**
 * GET /history — contrato C13 (WP-44). Promedio histórico REAL (no inventado
 * en el frontend), agregado de data/processed/train.parquet.
 * @param {number} storeNbr
 * @param {string} family
 * @returns {Promise<{store_nbr: number, family: string, avg_sales: number,
 *   median_sales: number, n_obs: number, by_day_of_week: Array<{day_of_week: number, avg_sales: number}>}>}
 */
export function getHistory(storeNbr, family) {
  const params = new URLSearchParams({ store_nbr: String(storeNbr), family });
  return get(`/history?${params.toString()}`);
}
