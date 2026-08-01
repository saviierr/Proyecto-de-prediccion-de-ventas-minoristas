import { cloneElement, useId } from "react";

/**
 * Envuelve un control de formulario (input/select) asociando label, hint y
 * error vía id/aria-describedby — evita que cada formulario reimplemente la
 * accesibilidad básica (HU-10: toda la funcionalidad debe ser operable y
 * comprensible sin depender solo de la posición visual).
 */
export default function Field({ label, error, hint, children }) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  const describedBy = [hintId, errorId].filter(Boolean).join(" ") || undefined;

  const control = cloneElement(children, {
    id,
    "aria-describedby": describedBy,
    "aria-invalid": error ? "true" : undefined,
  });

  return (
    <div className="field">
      <label htmlFor={id} className="field__label">{label}</label>
      {control}
      {hint && <p id={hintId} className="field__hint">{hint}</p>}
      {error && <p id={errorId} className="field__error" role="alert">{error}</p>}
    </div>
  );
}
