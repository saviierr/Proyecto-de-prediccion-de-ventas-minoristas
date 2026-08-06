/**
 * HU-02: traduce features_used (contrato C4) a lenguaje humano. Ningún nombre
 * de campo técnico (is_holiday, dcoilwtico...) debe llegar a pantalla.
 * Réplica de los ".factor" chips del prototipo (punto de color + texto — el
 * color nunca es el único portador de significado, HU-10).
 */
function isWeekend(dateStr) {
  const day = new Date(`${dateStr}T00:00:00Z`).getUTCDay(); // 0=domingo, 6=sábado
  return day === 0 || day === 6;
}

export default function FactorsList({ featuresUsed, onpromotion, date }) {
  const weekend = isWeekend(date);
  const items = [];

  if (featuresUsed.is_holiday) items.push({ fi: "holiday", text: "Feriado" });
  if (featuresUsed.is_event) items.push({ fi: "event", text: "Evento especial" });
  if (weekend) items.push({ fi: "weekend", text: "Fin de semana" });
  if (onpromotion > 0) items.push({ fi: "promo", text: `${onpromotion} unidades en promoción` });

  if (items.length === 0) {
    items.push({ fi: "neutral", text: "Día regular, sin feriado" });
  }

  return (
    <>
      <div className="factors">
        {items.map((item) => (
          <span className="factor" key={item.text}>
            <i className={`fi ${item.fi}`} aria-hidden="true" />
            {item.text}
          </span>
        ))}
      </div>
      <p className="note">
        Los factores se traducen a lenguaje de negocio — nunca se muestran nombres de variables
        técnicas.
        {featuresUsed.oil_is_fallback &&
          " Precio de petróleo estimado (dato no disponible para esta fecha)."}
        {featuresUsed.is_extended_horizon &&
          " Pronóstico extendido: más allá de la fecha con datos de petróleo observados, menor confianza."}
      </p>
    </>
  );
}
