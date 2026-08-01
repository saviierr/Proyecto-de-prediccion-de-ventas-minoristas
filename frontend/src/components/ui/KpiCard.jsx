export default function KpiCard({ label, value, sub, subVariant, valueVariant, icon }) {
  return (
    <div className="card kpi">
      <div className="k-label">
        <span>{label}</span>
        {icon}
      </div>
      <div className={`k-value${valueVariant ? ` k-value--${valueVariant}` : ""}`}>{value}</div>
      {sub && <div className={`k-sub${subVariant ? ` ${subVariant}` : ""}`}>{sub}</div>}
    </div>
  );
}
