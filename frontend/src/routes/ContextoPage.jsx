import { useEffect, useState } from "react";
import { getMeta, predictOne, getHistory } from "../api/predictApi.js";
import Field from "../components/ui/Field.jsx";
import Select from "../components/ui/Select.jsx";
import Button from "../components/ui/Button.jsx";
import Alert from "../components/ui/Alert.jsx";
import KpiCard from "../components/ui/KpiCard.jsx";
import HistoryChart from "../components/context/HistoryChart.jsx";
import FactorsList from "../components/prediction/FactorsList.jsx";
import { IconTrendUp } from "../components/icons/icons.jsx";

const emptyForm = { date: "", store_nbr: "", family: "", onpromotion: "0" };

// Misma convención que src/features.py y FactorsList.jsx: getUTCDay() (0=domingo)
// + 1 = day_of_week del pipeline (1=domingo ... 7=sábado).
function dayOfWeekFromDate(dateStr) {
  return new Date(`${dateStr}T00:00:00Z`).getUTCDay() + 1;
}

/**
 * WP-55: ubica la predicción dentro de la distribución histórica REAL (contrato
 * C13 extendido — p10/p25/p75/p90/p95/min/max, ver scripts/build_historical_avg.py)
 * en vez de dejar un "+412%" sin contexto de si es común o extraordinario.
 */
function percentileContext(prediction, history) {
  const { min_sales, p10, p25, median_sales, p75, p90, p95, max_sales } = history;
  if (prediction >= max_sales) return "el máximo histórico registrado o por encima de él — extraordinario";
  if (prediction >= p95) return "el 5% más alto jamás registrado para esta combinación";
  if (prediction >= p90) return "el 10% más alto registrado — muy por encima de lo habitual";
  if (prediction >= p75) return "el rango superior (top 25% de los días históricos)";
  if (prediction >= median_sales) return "por encima de la mediana, dentro de lo esperable";
  if (prediction >= p25) return "el rango típico de esta combinación";
  if (prediction <= min_sales) return "el mínimo histórico registrado o por debajo de él";
  if (prediction >= p10) return "el rango bajo (bottom 25% de los días históricos)";
  return "el 10% más bajo jamás registrado para esta combinación";
}

/**
 * HU-03 (WP-44): compara la predicción del modelo contra el promedio
 * histórico REAL (contrato C13, GET /history) — nunca un número inventado
 * en el frontend. El delta se calcula aquí a partir de dos valores que ya
 * vienen del backend.
 */
export default function ContextoPage() {
  const [meta, setMeta] = useState(null);
  const [metaError, setMetaError] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const [result, setResult] = useState(null);

  useEffect(() => {
    getMeta()
      .then(setMeta)
      .catch((error) => setMetaError(error.message));
  }, []);

  function updateField(field) {
    return (event) => setForm((prev) => ({ ...prev, [field]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitError(null);
    setSubmitting(true);
    try {
      const storeNbr = Number(form.store_nbr);
      const [prediction, history] = await Promise.all([
        predictOne({
          date: form.date,
          store_nbr: storeNbr,
          family: form.family,
          onpromotion: Number(form.onpromotion),
        }),
        getHistory(storeNbr, form.family),
      ]);
      const deltaPct = ((prediction.prediction - history.avg_sales) / history.avg_sales) * 100;
      setResult({ prediction, history, deltaPct, predictedDow: dayOfWeekFromDate(form.date) });
    } catch (error) {
      setResult(null);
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

  const storeOptions = meta.trained_stores.map((s) => ({
    value: String(s.store_nbr),
    label: `${s.city} · Tienda ${s.store_nbr}`,
  }));
  const familyOptions = meta.trained_families.map((f) => ({ value: f, label: f }));

  return (
    <section className="view">
      <div className="eyebrow">Contexto histórico</div>
      <h2 className="title">La predicción, en perspectiva</h2>
      <p className="lead">
        Compara la estimación del modelo contra lo que esta tienda y familia venden en un día
        promedio, y ubica esa estimación dentro de la distribución histórica real — no solo un
        promedio y una mediana sueltos.
      </p>

      <div className="card panel">
        <form onSubmit={handleSubmit} noValidate className="form-grid">
          <Field label="Fecha" hint={`Cualquier fecha futura a pronosticar, desde ${meta.date_min}`}>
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

          <Field label="Tienda">
            <Select
              options={storeOptions}
              placeholder="Selecciona una tienda"
              value={form.store_nbr}
              onChange={updateField("store_nbr")}
              required
            />
          </Field>

          <Field label="Familia">
            <Select
              options={familyOptions}
              placeholder="Selecciona una familia"
              value={form.family}
              onChange={updateField("family")}
              required
            />
          </Field>

          <Field label="En promoción" hint="0 si no hay promo">
            <input
              type="number"
              className="input"
              min="0"
              value={form.onpromotion}
              onChange={updateField("onpromotion")}
              required
            />
          </Field>

          <Button type="submit" variant="primary" disabled={submitting}>
            {submitting ? "Calculando…" : "Ver contexto"}
          </Button>
        </form>

        {submitError && <Alert variant="error">{submitError}</Alert>}
      </div>

      {result && (
        <div className="result-enter">
          <div className="kpis">
            <KpiCard
              icon={<IconTrendUp />}
              label="Predicción"
              value={Math.round(result.prediction.prediction).toLocaleString("es-EC")}
              sub="unidades para la fecha"
            />
            <KpiCard
              label="Promedio histórico"
              value={Math.round(result.history.avg_sales).toLocaleString("es-EC")}
              sub={`sobre ${result.history.n_obs.toLocaleString("es-EC")} días (${result.history.years_observed})`}
            />
            <KpiCard
              label="Mediana histórica"
              value={Math.round(result.history.median_sales).toLocaleString("es-EC")}
              sub="menos sensible a picos"
            />
            <KpiCard
              label="Desviación"
              value={`${result.deltaPct >= 0 ? "+" : ""}${result.deltaPct.toFixed(1)}%`}
              valueVariant={result.deltaPct >= 0 ? "up" : "down"}
              sub={result.deltaPct >= 0 ? "por encima de un día típico" : "por debajo de un día típico"}
              subVariant={result.deltaPct >= 0 ? "up" : "down"}
            />
          </div>

          <p className="note">
            Esta predicción cae en <b>{percentileContext(result.prediction.prediction, result.history)}</b>.
            Antecedentes reales para esta combinación: mínimo{" "}
            {Math.round(result.history.min_sales).toLocaleString("es-EC")}, máximo{" "}
            {Math.round(result.history.max_sales).toLocaleString("es-EC")} unidades, sobre{" "}
            {result.history.n_obs.toLocaleString("es-EC")} días observados entre{" "}
            {result.history.years_observed}.
          </p>

          <HistoryChart
            byDayOfWeek={result.history.by_day_of_week}
            avgSales={result.history.avg_sales}
            prediction={result.prediction.prediction}
            predictedDow={result.predictedDow}
          />

          {result.prediction.explanation && (
            <div className="card panel context-explanation">
              <h4>Por qué la predicción está donde está</h4>
              <FactorsList
                explanation={result.prediction.explanation}
                featuresUsed={result.prediction.features_used}
              />
            </div>
          )}
        </div>
      )}
    </section>
  );
}
