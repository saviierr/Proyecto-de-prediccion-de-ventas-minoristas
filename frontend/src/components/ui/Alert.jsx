import { IconAlert, IconCheck } from "../icons/icons.jsx";

const ICONS = { error: IconAlert, info: null, success: IconCheck };
const LABELS = { error: "Error: ", info: "", success: "" };

/**
 * HU-04 / HU-10: el estado nunca depende solo del color — siempre hay un
 * ícono y, para errores, un prefijo de texto explícito.
 */
export default function Alert({ variant = "info", children }) {
  const Icon = ICONS[variant];
  return (
    <div className={`alert alert--${variant}`} role={variant === "error" ? "alert" : "status"}>
      {Icon && <Icon />}
      <span>
        {LABELS[variant]}
        {children}
      </span>
    </div>
  );
}
