/**
 * Réplica del ".chip" del readout de Predicción. HU-10: no depende solo del
 * color — lleva flecha y signo explícitos. Usa --mint-on-tint/--clay-on-tint
 * (variantes de contraste corregido, ver tokens.css), no los tokens planos.
 */
export default function DeltaBadge({ pct }) {
  const positive = pct >= 0;
  const arrow = positive ? "▲" : "▼";
  const sign = positive ? "+" : "";
  return (
    <span className={`chip ${positive ? "up" : "down"}`}>
      <span aria-hidden="true">{arrow}</span>
      <span>
        {sign}
        {pct.toFixed(1)}% vs. promedio histórico
      </span>
    </span>
  );
}
