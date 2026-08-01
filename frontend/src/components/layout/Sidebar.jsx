import { useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import { getHealth, getMeta } from "../../api/predictApi.js";
import { IconHome, IconPredict, IconContext, IconCompare } from "../icons/icons.jsx";
import logoCF from "../img/LOGO-CF.png";

const links = [
  { to: "/", label: "Inicio", end: true, Icon: IconHome },
  { to: "/prediccion", label: "Predicción", Icon: IconPredict },
  { to: "/contexto", label: "Contexto", Icon: IconContext },
  { to: "/comparacion", label: "Comparación", Icon: IconCompare },
];

/**
 * Réplica del sidebar del prototipo. El pie con la ficha del modelo NO
 * reproduce los datos de ejemplo del prototipo (que describían el modelo de
 * Spark MLlib de WP-11, que nunca se sirve en producción) — usa /health y
 * /meta reales para mostrar el algoritmo y el rango de fechas que la API
 * efectivamente sirve (LightGBM, ver app/api.py).
 */
export default function Sidebar() {
  const [health, setHealth] = useState(null);
  const [meta, setMeta] = useState(null);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => { });
    getMeta().then(setMeta).catch(() => { });
  }, []);

  return (
    <aside className="side">
      <div className="brand">
        <img src={logoCF} alt="Logo Corporación Favorita" className="mark" />
        <div>
          <h1>Corporación Favorita</h1>
          <span>Inteligencia de Demanda</span>
        </div>
      </div>

      <nav>
        {links.map(({ to, label, end, Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) => `navlink${isActive ? " active" : ""}`}
          >
            <Icon />
            {label}
          </NavLink>
        ))}
      </nav>

      <footer>
        Modelo: <b>{health ? health.algorithm : "Cargando…"}</b>
        <br />
        Versión: <b>{health ? health.model_version : "—"}</b>
        <br />
        Histórico: <b>{meta ? `${meta.date_min} a ${meta.date_max}` : "—"}</b>
      </footer>
    </aside>
  );
}
