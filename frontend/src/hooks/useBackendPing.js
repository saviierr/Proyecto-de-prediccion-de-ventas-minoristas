import { useEffect, useState } from "react";

// El free tier de Render "duerme" el backend tras inactividad; el primer
// request tras eso puede tardar hasta ~50s en responder, más que el
// TIMEOUT_MS (8s) de un solo intento del cliente HTTP (contrato C12). Estos
// reintentos cubren ese arranque en frío sin cambiar el timeout por request.
const RETRY_DELAYS_MS = [3000, 5000, 8000, 8000, 8000];

/**
 * Ejecuta `fetcher` con reintentos ante caídas transitorias. Devuelve
 * { state: "checking" | "ok" | "error", data, error }.
 */
export function useBackendPing(fetcher) {
  const [result, setResult] = useState({ state: "checking" });

  useEffect(() => {
    let cancelled = false;

    async function run() {
      for (let attempt = 0; attempt <= RETRY_DELAYS_MS.length; attempt++) {
        try {
          const data = await fetcher();
          if (!cancelled) setResult({ state: "ok", data });
          return;
        } catch (error) {
          if (attempt === RETRY_DELAYS_MS.length) {
            if (!cancelled) setResult({ state: "error", error });
            return;
          }
          await new Promise((resolve) => setTimeout(resolve, RETRY_DELAYS_MS[attempt]));
        }
      }
    }

    run();

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [fetcher]);

  return result;
}
