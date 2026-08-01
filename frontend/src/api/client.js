import { API_BASE_URL } from "../config.js";

// Contrato C12 (WP-42): más allá de TIMEOUT_MS sin respuesta, se asume que el
// backend está vivo pero colgado (no caído) y se aborta la espera.
const TIMEOUT_MS = 8000;

/**
 * El campo `detail` de un 422 tiene dos formas posibles según quién lo genere:
 * - HTTPException manual (503/500) o el handler de FeatureError: `detail` es un string.
 * - Un field_validator de Pydantic (store/family/date inválidos): FastAPI lo
 *   envuelve en una lista de objetos {msg, loc, ...} con prefijo "Value error, ".
 * Ambos casos deben terminar en el mismo texto humano para el usuario (HU-04).
 */
function extractDetailMessage(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((e) => (typeof e?.msg === "string" ? e.msg.replace(/^Value error, /, "") : null))
      .filter(Boolean)
      .join(" ");
  }
  return undefined;
}

/**
 * Error de API clasificado según el contrato C12 (WP-42):
 * "connection" | "timeout" | "validation" | "server".
 * El mensaje ya es el texto humano final a mostrar (HU-04).
 */
export class ApiError extends Error {
  constructor(status, message, category) {
    super(message);
    this.status = status;
    this.category = category;
  }
}

async function request(path, { method = "GET", body } = {}) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), TIMEOUT_MS);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
  } catch (error) {
    if (error.name === "AbortError") {
      throw new ApiError(0, "El backend tardó demasiado en responder. Intenta de nuevo.", "timeout");
    }
    // fetch lanza TypeError cuando la API no responde en absoluto (caída, CORS, red).
    throw new ApiError(0, "No se pudo conectar con el backend.", "connection");
  } finally {
    clearTimeout(timeoutId);
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const category = response.status >= 500 ? "server" : "validation";
    const message = extractDetailMessage(data?.detail) || `Error HTTP ${response.status}`;
    throw new ApiError(response.status, message, category);
  }

  return data;
}

export function get(path) {
  return request(path);
}

export function post(path, body) {
  return request(path, { method: "POST", body });
}
