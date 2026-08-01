import FactorsList from "./FactorsList.jsx";
import DeltaBadge from "../ui/DeltaBadge.jsx";
import { formatDateEs } from "../../utils/formatDate.js";

/**
 * Réplica del ".readout" del prototipo (figure + detail). El chip de
 * desviación y el "rmeta" son opcionales: dependen de que GET /history haya
 * resuelto para esta tienda/familia (contrato C13, WP-44). Si no está
 * disponible todavía o falló, el número principal se muestra igual — el
 * contexto histórico es un enriquecimiento, no un bloqueo (HU-01).
 *
 * "Confianza del modelo · alta" no es una cifra inventada: las 660
 * combinaciones tienda×familia entrenadas tienen todas ≥1.653 observaciones
 * reales (verificado en WP-44), así que el piso de confianza es
 * consistentemente alto para cualquier combinación válida.
 */
export default function PredictionResult({ result, history, onpromotion, date }) {
  const deltaPct = history ? ((result.prediction - history.avg_sales) / history.avg_sales) * 100 : null;
  const dateLabel = formatDateEs(date);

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
            <br />
            Confianza del modelo · alta (
            <b>{history.n_obs.toLocaleString("es-EC")}</b> días observados)
          </div>
        )}
      </div>

      <div className="detail">
        <h4>Qué está moviendo esta cifra</h4>
        <FactorsList featuresUsed={result.features_used} onpromotion={onpromotion} date={date} />
      </div>
    </div>
  );
}
