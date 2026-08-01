import { useLocation } from "react-router-dom";
import BackendStatusBadge from "./BackendStatusBadge.jsx";

const CRUMB_NAMES = {
  "/": "Inicio",
  "/prediccion": "Predicción",
  "/contexto": "Contexto",
  "/comparacion": "Comparación",
};

export default function Topbar() {
  const location = useLocation();
  const crumb = CRUMB_NAMES[location.pathname] ?? "";

  return (
    <div className="topbar">
      <div className="crumb">
        Panel · <b>{crumb}</b>
      </div>
      <div className="status">
        <BackendStatusBadge />
      </div>
    </div>
  );
}
