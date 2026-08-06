/**
 * WP-55: ya no traduce flags booleanos a chips sin magnitud ("Feriado",
 * "12 unidades en promoción"). Consume result.explanation.top_features —
 * la contribución real de cada característica a ESTA predicción concreta
 * (TreeSHAP nativo de LightGBM, ver src/explain.py) — y renderiza la
 * narrativa que el backend ya generó a partir de datos históricos reales.
 * Ningún nombre de campo técnico (is_holiday, dcoilwtico...) llega a
 * pantalla suelto; solo aparece dentro de la frase de negocio ya construida.
 */
export default function FactorsList({ explanation, featuresUsed }) {
  const { top_features: topFeatures, caveat } = explanation;

  return (
    <>
      <ul className="factor-narratives">
        {topFeatures.map((f) => {
          const up = f.impact_pct >= 0;
          return (
            <li className="factor-narrative" key={f.feature}>
              <span className={`factor-narrative__impact ${up ? "up" : "down"}`}>
                {up ? "▲" : "▼"} {Math.abs(f.impact_pct).toFixed(0)}%
              </span>
              <p className="factor-narrative__text">{f.narrative}</p>
            </li>
          );
        })}
      </ul>
      <p className="note">
        Explicación calculada con TreeSHAP (LightGBM) sobre esta predicción específica — no es un
        texto fijo.
        {featuresUsed.oil_is_fallback &&
          " Precio de petróleo estimado (dato no disponible para esta fecha)."}
        {featuresUsed.is_extended_horizon &&
          " Pronóstico extendido: más allá de la fecha con datos de petróleo observados, menor confianza."}
        {caveat && ` ${caveat}`}
      </p>
    </>
  );
}
