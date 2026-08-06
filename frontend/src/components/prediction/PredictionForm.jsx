import { useEffect, useState } from "react";
import Field from "../ui/Field.jsx";
import Select from "../ui/Select.jsx";
import Button from "../ui/Button.jsx";
import Alert from "../ui/Alert.jsx";
import { getMeta, predictOne } from "../../api/predictApi.js";

const emptyForm = { date: "", store_nbr: "", family: "", onpromotion: "0" };

/**
 * HU-01: formulario de predicción individual. HU-04: los errores de la API
 * (ya en español, ver docs/WP-33_resultados_pruebas.md) se muestran tal cual,
 * sin traceback ni mensaje genérico.
 */
export default function PredictionForm({ onSuccess }) {
  const [meta, setMeta] = useState(null);
  const [metaError, setMetaError] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);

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
      const payload = {
        date: form.date,
        store_nbr: Number(form.store_nbr),
        family: form.family,
        onpromotion: Number(form.onpromotion),
      };
      const result = await predictOne(payload);
      onSuccess(result, payload);
    } catch (error) {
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
    <div className="card panel">
      <form onSubmit={handleSubmit} noValidate className="form-grid">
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
          {submitting ? "Calculando…" : "Predecir"}
        </Button>
      </form>

      {submitError && <Alert variant="error">{submitError}</Alert>}
    </div>
  );
}
