import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { get, post, ApiError } from "./client.js";

function mockFetchOnce({ ok, status, json }) {
  global.fetch = vi.fn().mockResolvedValue({
    ok,
    status,
    json: () => Promise.resolve(json),
  });
}

describe("client.js — contrato C12 (WP-42)", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    vi.useRealTimers();
  });

  it("GET exitoso devuelve el JSON parseado", async () => {
    mockFetchOnce({ ok: true, status: 200, json: { status: "ok" } });
    const data = await get("/health");
    expect(data).toEqual({ status: "ok" });
  });

  it("REGRESIÓN WP-41: detail como string (HTTPException/FeatureError) se usa tal cual", async () => {
    mockFetchOnce({ ok: false, status: 503, json: { detail: "El modelo no está disponible." } });
    await expect(post("/predict", {})).rejects.toMatchObject({
      message: "El modelo no está disponible.",
      status: 503,
      category: "server",
    });
  });

  it("REGRESIÓN WP-41: detail como lista de errores de Pydantic ya NO produce '[object Object]'", async () => {
    // Shape real observado en WP-41 al enviar una fecha fuera de rango contra la API real.
    mockFetchOnce({
      ok: false,
      status: 422,
      json: {
        detail: [
          {
            type: "value_error",
            loc: ["body", "date"],
            msg: "Value error, Fecha 2030-01-01 fuera de rango. Valores válidos: 2013-01-01 a 2017-12-26",
            input: "2030-01-01",
          },
        ],
      },
    });
    const error = await post("/predict", {}).catch((e) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error.message).toBe("Fecha 2030-01-01 fuera de rango. Valores válidos: 2013-01-01 a 2017-12-26");
    expect(error.message).not.toContain("[object Object]");
    expect(error.category).toBe("validation");
  });

  it("un 500 se clasifica como category='server'", async () => {
    mockFetchOnce({ ok: false, status: 500, json: { detail: "Error interno en predicción." } });
    await expect(post("/predict", {})).rejects.toMatchObject({ category: "server" });
  });

  it("un 422 se clasifica como category='validation'", async () => {
    mockFetchOnce({ ok: false, status: 422, json: { detail: "Tienda 999 no entrenada." } });
    await expect(post("/predict", {})).rejects.toMatchObject({ category: "validation" });
  });

  it("un fallo de red (backend caído) se clasifica como category='connection'", async () => {
    global.fetch = vi.fn().mockRejectedValue(new TypeError("Failed to fetch"));
    await expect(get("/health")).rejects.toMatchObject({
      category: "connection",
      message: "No se pudo conectar con el backend.",
    });
  });

  it("un backend que no responde a tiempo se clasifica como category='timeout'", async () => {
    vi.useFakeTimers();
    global.fetch = vi.fn((url, options) => {
      return new Promise((_resolve, reject) => {
        options.signal.addEventListener("abort", () => {
          const err = new Error("The operation was aborted");
          err.name = "AbortError";
          reject(err);
        });
      });
    });

    const pending = get("/health");
    const assertion = expect(pending).rejects.toMatchObject({
      category: "timeout",
      message: "El backend tardó demasiado en responder. Intenta de nuevo.",
    });
    await vi.advanceTimersByTimeAsync(9000); // TIMEOUT_MS (C12) = 8000
    await assertion;
  });
});
