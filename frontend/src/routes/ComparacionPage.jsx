import { useEffect, useState } from "react";
import { getMeta, predictBatch, getHistory } from "../api/predictApi.js";
import Field from "../components/ui/Field.jsx";
import Select from "../components/ui/Select.jsx";
import Button from "../components/ui/Button.jsx";
import Alert from "../components/ui/Alert.jsx";
import StoreChecklist from "../components/comparison/StoreChecklist.jsx";
import { formatDateEs } from "../utils/formatDate.js";

const MAX_STORES = 10; // contrato C4: POST /predict/batch acepta máximo 10 ítems.
const emptyForm = { family: "", date: "" };

/**
 * WP-55: convierte el ranking en una recomendación fundamentada — combina la
 * posición real, la desviación real contra el propio histórico de esa tienda
 * (contrato C13) y el factor de mayor peso real que el modelo usó para ESA
 * fila concreta (contrato C16, TreeSHAP). Nada de esto es texto fijo: cambia
 * fila por fila porque los datos que lo alimentan cambian fila por fila.
 */
function rowReason(row, rank, total) {
  const posClause =
    rank === 1
      ? "ocupa el primer lugar"
      : rank === total
        ? "aparece en el último lugar de esta comparación"
        : `ocupa la posición ${rank} de ${total}`;
  const deltaClause =
    row.deltaPct >= 0
      ? `vende un ${row.deltaPct.toFixed(0)}% más que su propio promedio histórico para esta fecha`
      : `vende un ${Math.abs(row.deltaPct).toFixed(0)}% menos que su propio promedio histórico para esta fecha`;
  const driver = row.topFeature ? ` ${row.topFeature.narrative}` : "";
  return `${row.label} ${posClause}: ${deltaClause}.${driver}`;
}

/**
 * HU-05/HU-06 (User Flow 2, WP-13): comparación multi-tienda para priorizar
 * despachos. Usa POST /predict/batch (una sola llamada para las N tiendas
 * seleccionadas, contrato C4) y GET /history por tienda (contrato C13) para
 * la columna "vs. promedio". El prototipo mostraba un <select> de una sola
 * opción como marcador de posición para "elegir tiendas" — aquí es un
 * checklist real (StoreChecklist.jsx), porque no puede quedar como maqueta.
 */
export default function ComparacionPage() {
  const [meta, setMeta] = useState(null);
  const [metaError, setMetaError] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [selectedStores, setSelectedStores] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const [rows, setRows] = useState(null);
  const [submittedFamily, setSubmittedFamily] = useState(null);
  const [submittedDate, setSubmittedDate] = useState(null);

  useEffect(() => {
    getMeta()
      .then((data) => {
        setMeta(data);
        setSelectedStores(data.trained_stores.slice(0, 5).map((s) => s.store_nbr));
      })
      .catch((error) => setMetaError(error.message));
  }, []);

  function toggleStore(storeNbr) {
    setSelectedStores((prev) =>
      prev.includes(storeNbr) ? prev.filter((s) => s !== storeNbr) : [...prev, storeNbr].slice(0, MAX_STORES),
    );
  }

  function updateField(field) {
    return (event) => setForm((prev) => ({ ...prev, [field]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitError(null);
    setSubmitting(true);
    try {
      const items = selectedStores.map((store_nbr) => ({
        date: form.date,
        store_nbr,
        family: form.family,
        onpromotion: 0,
      }));

      const [predictions, histories] = await Promise.all([
        predictBatch(items),
        Promise.all(selectedStores.map((store_nbr) => getHistory(store_nbr, form.family))),
      ]);

      const storeMeta = new Map(meta.trained_stores.map((s) => [s.store_nbr, s]));
      const combined = selectedStores.map((store_nbr, i) => {
        const s = storeMeta.get(store_nbr);
        const prediction = predictions[i].prediction;
        const deltaPct = ((prediction - histories[i].avg_sales) / histories[i].avg_sales) * 100;
        const topFeature = predictions[i].explanation?.top_features?.[0] ?? null;
        return { store_nbr, label: `${s.city} · Tienda ${store_nbr}`, prediction, deltaPct, topFeature };
      });
      combined.sort((a, b) => b.prediction - a.prediction);

      setRows(combined);
      setSubmittedFamily(form.family);
      setSubmittedDate(form.date);
    } catch (error) {
      setRows(null);
      setSubmitError(error.message);
    } finally {
      setSubmitting(false);
    }
  }

  if (metaError) {
    return <Alert variant="error">No se pudieron cargar las tiendas y familias: {metaError}</Alert>;
  }

  if (!meta) {
    return <p className="lead">Cargando tiendas y familias disponibles…</p>;
  }

  const familyOptions = meta.trained_families.map((f) => ({ value: f, label: f }));
  const maxPrediction = rows && rows.length ? Math.max(...rows.map((r) => r.prediction)) : 0;

  return (
    <section className="view">
      <div className="eyebrow">Comparación multi-tienda</div>
      <h2 className="title">¿Dónde despachar primero?</h2>
      <p className="lead">
        Predice la misma familia en varias tiendas a la vez y ordena por demanda esperada para
        priorizar la distribución del día.
      </p>

      <div className="card panel">
        <form onSubmit={handleSubmit} noValidate className="compare-form">
          <div className="compare-form__row">
            <Field label="Familia">
              <Select
                options={familyOptions}
                placeholder="Selecciona una familia"
                value={form.family}
                onChange={updateField("family")}
                required
              />
            </Field>
            <Field label="Fecha" hint={`Cualquier fecha futura, desde ${meta.date_min}`}>
              <input
                type="date"
                className="input"
                min={meta.date_min}
                max={meta.date_max}
                value={form.date}
                onChange={updateField("date")}
                required
              />
            </Field>
            <Button type="submit" variant="primary" disabled={submitting || selectedStores.length === 0}>
              {submitting ? "Calculando…" : "Comparar"}
            </Button>
          </div>

          <StoreChecklist
            stores={meta.trained_stores}
            selected={selectedStores}
            onToggle={toggleStore}
            max={MAX_STORES}
          />
        </form>

        {submitError && <Alert variant="error">{submitError}</Alert>}
      </div>

      {rows && (
        <div className="card chart-wrap result-enter">
          <div className="chart-head">
            <div>
              <h4>Demanda esperada por tienda · {submittedFamily}</h4>
              <p>{formatDateEs(submittedDate)} · ordenado de mayor a menor</p>
            </div>
            <div className="legend">
              <span>
                <i className="legend-swatch legend-swatch--forest" />
                Predicción del modelo
              </span>
            </div>
          </div>

          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th className="col-rank">#</th>
                  <th>Tienda</th>
                  <th className="col-bar">Demanda esperada</th>
                  <th>Unidades</th>
                  <th>vs. promedio</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r, i) => {
                  // Ancho de la barra: proporcional al valor real de esta fila
                  // frente al máximo del lote (dato calculado en tiempo de
                  // ejecución, no un token de diseño — análogo a la geometría
                  // de una barra de gráfico).
                  const widthPct = maxPrediction > 0 ? (r.prediction / maxPrediction) * 100 : 0;
                  return (
                    <tr key={r.store_nbr}>
                      <td className="rank">{i + 1}</td>
                      <td>{r.label}</td>
                      <td>
                        <span className="cell-bar" style={{ width: `${widthPct}%` }} />
                      </td>
                      <td className="num">{Math.round(r.prediction).toLocaleString("es-EC")}</td>
                      <td className={`num ${r.deltaPct >= 0 ? "k-value--up" : "k-value--down"}`}>
                        {r.deltaPct >= 0 ? "+" : ""}
                        {r.deltaPct.toFixed(0)}%
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="context-explanation">
            <h4>Por qué este orden</h4>
            <ul className="factor-narratives">
              {rows.map((r, i) => {
                const up = (r.topFeature?.impact_pct ?? r.deltaPct) >= 0;
                return (
                  <li className="factor-narrative" key={r.store_nbr}>
                    <span className={`factor-narrative__impact ${up ? "up" : "down"}`}>
                      {up ? "▲" : "▼"} #{i + 1}
                    </span>
                    <p className="factor-narrative__text">{rowReason(r, i + 1, rows.length)}</p>
                  </li>
                );
              })}
            </ul>
          </div>
        </div>
      )}

      <p className="note">
        La predicción de las {selectedStores.length || "N"} tiendas usa una sola llamada a{" "}
        <span className="code">POST /predict/batch</span>; la columna "vs. promedio" usa{" "}
        <span className="code">GET /history</span> por tienda. Sin datos inventados.
      </p>
    </section>
  );
}
