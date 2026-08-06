import { NavLink } from "react-router-dom";
import { getHealth, getMeta } from "../../api/predictApi.js";
import { useBackendPing } from "../../hooks/useBackendPing.js";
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
 * /meta reales para mostrar el algoritmo y el modelo servido (LightGBM, ver
 * app/api.py). WP-54: el pie muestra el PERÍODO DE ENTRENAMIENTO
 * (training_data_start/end) como dato contextual, no el rango de fechas
 * pronosticables — ese rango no tiene techo de negocio, mostrar aquí su
 * techo técnico (2100) confundiría al usuario haciéndolo parecer un límite.
 */
export default function Sidebar() {
  const health = useBackendPing(getHealth);
  const meta = useBackendPing(getMeta);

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
        Modelo:{" "}
        <b>
          {health.state === "ok"
            ? health.data.algorithm
            : health.state === "error"
              ? "No disponible"
              : "Cargando…"}
        </b>
        <br />
        Versión: <b>{health.state === "ok" ? health.data.model_version : "—"}</b>
        <br />
        Datos de entrenamiento:{" "}
        <b>
          {meta.state === "ok"
            ? `${meta.data.training_data_start.slice(0, 4)}–${meta.data.training_data_end.slice(0, 4)}`
            : "—"}
        </b>
      </footer>
    </aside>
  );
}
