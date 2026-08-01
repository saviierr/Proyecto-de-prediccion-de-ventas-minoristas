// Contrato C8: la URL del backend viene SOLO de esta variable de entorno.
// Ningún otro archivo debe hardcodear la URL de la API.
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
