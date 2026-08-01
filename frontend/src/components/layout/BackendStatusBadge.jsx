import { getHealth } from "../../api/predictApi.js";
import { useBackendPing } from "../../hooks/useBackendPing.js";

/**
 * Réplica de los "pills" del topbar del prototipo. El punto de color nunca
 * es el único indicador de estado (HU-10) — siempre va acompañado de texto.
 */
export default function BackendStatusBadge() {
  const status = useBackendPing(getHealth);

  if (status.state === "checking") {
    return (
      <span className="pill">
        <span className="dot dot--pending" aria-hidden="true" />
        Verificando backend…
      </span>
    );
  }

  if (status.state === "error") {
    return (
      <span className="pill">
        <span className="dot dot--error" aria-hidden="true" />
        Backend no disponible
      </span>
    );
  }

  return (
    <>
      <span className="pill">
        <span className="dot" aria-hidden="true" />
        Backend conectado
      </span>
      <span className="pill">Modelo activo · v{status.data.model_version}</span>
    </>
  );
}
