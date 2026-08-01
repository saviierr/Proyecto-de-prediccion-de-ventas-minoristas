/**
 * El prototipo mostraba un <select> de una sola opción con el texto fijo
 * "4 tiendas seleccionadas" — no era un control real. Aquí se reemplaza por
 * un checklist funcional (fieldset + legend, accesible como grupo) porque
 * elegir varias tiendas es la acción central de esta pantalla y no puede
 * quedar como una maqueta. Tope de 10 = límite real del contrato C4
 * (POST /predict/batch, máximo 10 ítems por solicitud).
 */
export default function StoreChecklist({ stores, selected, onToggle, max }) {
  return (
    <fieldset className="field field-fieldset">
      <legend className="field__label">
        Tiendas ({selected.length}/{max})
      </legend>
      <div className="store-checklist">
        {stores.map((s) => {
          const checked = selected.includes(s.store_nbr);
          const disabled = !checked && selected.length >= max;
          return (
            <label
              key={s.store_nbr}
              className={`store-check${checked ? " store-check--checked" : ""}`}
            >
              <input
                type="checkbox"
                checked={checked}
                disabled={disabled}
                onChange={() => onToggle(s.store_nbr)}
              />
              {s.city} · {s.store_nbr}
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
