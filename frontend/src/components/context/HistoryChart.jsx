import { BarChart, Bar, XAxis, YAxis, Cell, Tooltip, ReferenceLine, ResponsiveContainer } from "recharts";

const DOW_LABEL = { 1: "Dom", 2: "Lun", 3: "Mar", 4: "Mié", 5: "Jue", 6: "Vie", 7: "Sáb" };
const DOW_FULL = {
  1: "domingo", 2: "lunes", 3: "martes", 4: "miércoles", 5: "jueves", 6: "viernes", 7: "sábado",
};

/**
 * HU-03: promedio histórico REAL por día de la semana (contrato C13) vs. la
 * predicción del modelo. Nunca se rotula nada como "real" para fechas
 * futuras — la única serie "real" aquí es el promedio histórico, que ya
 * ocurrió; la predicción se marca explícitamente como tal.
 *
 * byDayOfWeek: [{day_of_week, avg_sales}] — 7 puntos, contrato C13.
 * avgSales: promedio general real de esta tienda+familia (para el % por día).
 * prediction: número — predicción del modelo para la fecha elegida.
 * predictedDow: día de la semana (1..7) de la fecha elegida, para resaltarlo.
 *
 * WP-55: el tooltip y la nota inferior traducen la misma serie real a un
 * porcentaje relativo al promedio y a una lectura de estacionalidad —
 * derivado 100% de byDayOfWeek/avgSales, sin llamada adicional al backend.
 */
export default function HistoryChart({ byDayOfWeek, avgSales, prediction, predictedDow }) {
  const data = byDayOfWeek.map((d) => ({
    dow: d.day_of_week,
    dia: DOW_LABEL[d.day_of_week],
    promedio: Math.round(d.avg_sales),
    esDiaPredicho: d.day_of_week === predictedDow,
    deltaPct: avgSales > 0 ? (d.avg_sales / avgSales - 1) * 100 : 0,
  }));

  const predictedDayData = data.find((d) => d.esDiaPredicho);
  const maxDay = data.reduce((a, b) => (b.promedio > a.promedio ? b : a), data[0]);
  const minDay = data.reduce((a, b) => (b.promedio < a.promedio ? b : a), data[0]);
  const hasSeasonality = maxDay.promedio > 0 && (maxDay.promedio - minDay.promedio) / maxDay.promedio > 0.15;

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
            formatter={(v, _name, props) => {
              const delta = props.payload.deltaPct;
              const deltaLabel = `${delta >= 0 ? "+" : ""}${delta.toFixed(0)}% vs. promedio`;
              return [`${v} (${deltaLabel})`, "Promedio histórico"];
            }}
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

      {predictedDayData && (
        <p className="note">
          Los {DOW_FULL[predictedDow]} venden en promedio{" "}
          {predictedDayData.deltaPct >= 0
            ? `un ${predictedDayData.deltaPct.toFixed(0)}% más`
            : `un ${Math.abs(predictedDayData.deltaPct).toFixed(0)}% menos`}{" "}
          que un día típico de la semana para esta combinación (histórico real).{" "}
          {hasSeasonality
            ? `Hay estacionalidad semanal clara: ${DOW_FULL[maxDay.dow]} es el día de mayor demanda y ${DOW_FULL[minDay.dow]} el de menor.`
            : "La demanda es relativamente estable a lo largo de la semana para esta combinación."}
        </p>
      )}
    </div>
  );
}
