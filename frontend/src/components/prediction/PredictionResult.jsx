import FactorsList from "./FactorsList.jsx";
import DeltaBadge from "../ui/DeltaBadge.jsx";
import { formatDateEs } from "../../utils/formatDate.js";

/**
 * Réplica del ".readout" del prototipo (figure + detail). El chip de
 * desviación y el "rmeta" de promedio son opcionales: dependen de que
 * GET /history haya resuelto para esta tienda/familia (contrato C13, WP-44).
 * Si no está disponible todavía o falló, el número principal se muestra
 * igual — el contexto histórico es un enriquecimiento, no un bloqueo (HU-01).
 *
 * WP-55: se retiró el bloque "Confianza del modelo · alta" (era un string
 * fijo, nunca variaba con la predicción — ver docs/WP-55_resultados_explicabilidad.md).
 * En su lugar, el rango esperado y el R² vienen de explanation (contrato C16),
 * calculados por predicción a partir del RMSE/R² reales de validación del
 * modelo (models/model_final.joblib), nunca inventados en el frontend.
 */
export default function PredictionResult({ result, history, onpromotion, date }) {
  const deltaPct = history ? ((result.prediction - history.avg_sales) / history.avg_sales) * 100 : null;
  const dateLabel = formatDateEs(date);
  const { explanation } = result;

  return (
    <div className="card readout result-enter" role="status">
      <div className="figure">
        <div className="rlabel">Venta esperada</div>
        <div className="rnum">
          {result.prediction.toLocaleString("es-EC", { maximumFractionDigits: 0 })}
        </div>
        <div className="runit">
          {result.unit} · {dateLabel}
        </div>

        {deltaPct !== null && <DeltaBadge pct={deltaPct} />}

        {history && (
          <div className="rmeta">
            Promedio de referencia <b>{Math.round(history.avg_sales).toLocaleString("es-EC")}</b>
          </div>
        )}

        {explanation && (
          <div className="rmeta">
            Rango esperado{" "}
            <b>
              {Math.round(explanation.interval_low).toLocaleString("es-EC")}–
              {Math.round(explanation.interval_high).toLocaleString("es-EC")}
            </b>
            <br />
            <span className="rmeta-basis">
              {explanation.interval_basis} · R² {explanation.model_r2.toFixed(2)} en validación
            </span>
          </div>
        )}
      </div>

      <div className="detail">
        <h4>Qué está moviendo esta cifra</h4>
        {explanation && (
          <FactorsList explanation={explanation} featuresUsed={result.features_used} />
        )}
      </div>
    </div>
  );
}
