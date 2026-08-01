/**
 * "2017-08-16" -> "16 ago 2017". BUG real encontrado en verificación manual:
 * new Date(...Z) construye el instante UTC correcto, pero toLocaleDateString
 * sin `timeZone` lo vuelve a formatear en la zona horaria LOCAL del
 * navegador — en cualquier huso horario detrás de UTC (incluido Ecuador,
 * UTC-5) esto corría la fecha un día hacia atrás. `timeZone: "UTC"` es
 * obligatorio aquí, no opcional.
 */
export function formatDateEs(dateStr) {
  return new Date(`${dateStr}T00:00:00Z`).toLocaleDateString("es-EC", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}
