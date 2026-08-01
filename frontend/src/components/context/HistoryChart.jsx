import { BarChart, Bar, XAxis, YAxis, Cell, Tooltip, ReferenceLine, ResponsiveContainer } from "recharts";

const DOW_LABEL = { 1: "Dom", 2: "Lun", 3: "Mar", 4: "Mié", 5: "Jue", 6: "Vie", 7: "Sáb" };

/**
 * HU-03: promedio histórico REAL por día de la semana (contrato C13) vs. la
 * predicción del modelo. Nunca se rotula nada como "real" para fechas
 * futuras — la única serie "real" aquí es el promedio histórico, que ya
 * ocurrió; la predicción se marca explícitamente como tal.
 *
 * byDayOfWeek: [{day_of_week, avg_sales}] — 7 puntos, contrato C13.
 * prediction: número — predicción del modelo para la fecha elegida.
 * predictedDow: día de la semana (1..7) de la fecha elegida, para resaltarlo.
 */
export default function HistoryChart({ byDayOfWeek, prediction, predictedDow }) {
  const data = byDayOfWeek.map((d) => ({
    dia: DOW_LABEL[d.day_of_week],
    promedio: Math.round(d.avg_sales),
    esDiaPredicho: d.day_of_week === predictedDow,
  }));

  return (
    <div className="card chart-wrap">
      <div className="chart-head">
        <div>
          <h4>Promedio histórico por día de la semana</h4>
          <p>La barra ámbar es el día que estás prediciendo. La línea marca la predicción del modelo (no un dato real).</p>
        </div>
        <div className="legend">
          <span>
            <i className="legend-swatch legend-swatch--forest" />
            Promedio histórico
          </span>
          <span>
            <i className="legend-swatch legend-swatch--amber" />
            Día predicho
          </span>
        </div>
      </div>

      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={data} margin={{ top: 24, right: 8, left: 0, bottom: 0 }}>
          <XAxis
            dataKey="dia"
            tickLine={false}
            axisLine={{ stroke: "var(--line)" }}
            tick={{ fontFamily: "var(--mono)", fontSize: 11, fill: "var(--muted)" }}
          />
          <YAxis
            tickLine={false}
            axisLine={false}
            width={44}
            tick={{ fontFamily: "var(--mono)", fontSize: 11, fill: "var(--muted)" }}
          />
          <Tooltip
            formatter={(v) => [v, "Promedio histórico"]}
            contentStyle={{
              fontFamily: "var(--mono)",
              fontSize: 12,
              border: "1px solid var(--line)",
              borderRadius: "var(--radius-sm)",
              boxShadow: "var(--shadow)",
            }}
          />
          <ReferenceLine
            y={Math.round(prediction)}
            stroke="var(--forest-deep)"
            strokeDasharray="4 4"
            label={{
              value: `Predicción: ${Math.round(prediction)}`,
              position: "top",
              fill: "var(--forest-deep)",
              fontSize: 11,
              fontFamily: "var(--mono)",
            }}
          />
          <Bar dataKey="promedio" name="Promedio histórico" radius={[3, 3, 0, 0]}>
            {data.map((d) => (
              <Cell key={d.dia} fill={d.esDiaPredicho ? "var(--amber)" : "var(--forest)"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
