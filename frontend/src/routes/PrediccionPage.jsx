import { useState } from "react";
import PredictionForm from "../components/prediction/PredictionForm.jsx";
import PredictionResult from "../components/prediction/PredictionResult.jsx";
import { getHistory } from "../api/predictApi.js";

/**
 * HU-01: el resultado es un estado inline de esta misma pantalla, no una ruta
 * aparte (ver C10 en PLAN_WP41_PANTALLAS_PRINCIPALES.md). Además de
 * predictOne() (vía PredictionForm), esta página llama a getHistory() para
 * el chip de desviación del readout — un enriquecimiento, no un bloqueo: si
 * falla, la predicción ya obtenida se sigue mostrando sin el chip.
 */
export default function PrediccionPage() {
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState(null);
  const [submitted, setSubmitted] = useState(null);

  async function handleSuccess(newResult, payload) {
    setResult(newResult);
    setSubmitted(payload);
    setHistory(null);
    try {
      const h = await getHistory(payload.store_nbr, payload.family);
      setHistory(h);
    } catch {
      // Contexto histórico opcional — la predicción ya se muestra sin él.
    }
  }

  return (
    <section className="view">
      <div className="eyebrow">Predicción individual</div>
      <h2 className="title">¿Cuánto venderá esta percha?</h2>
      <p className="lead">
        Elige tienda, familia y fecha. El modelo estima la venta esperada y explica qué factores
        la mueven.
      </p>

      <PredictionForm onSuccess={handleSuccess} />

      {result && submitted && (
        <PredictionResult
          result={result}
          history={history}
          onpromotion={submitted.onpromotion}
          date={submitted.date}
        />
      )}
    </section>
  );
}
