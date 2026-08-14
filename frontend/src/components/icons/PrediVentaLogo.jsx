export default function PrediVentaLogo({ className = "mark", size = 40 }) {
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 100 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-label="Logo PrediVenta"
      role="img"
    >
      <defs>
        {/* Fondo con degradado naranja cálido vibrante */}
        <linearGradient id="pvBgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#FF6200" />
          <stop offset="50%" stop-color="#F24400" />
          <stop offset="100%" stop-color="#D92800" />
        </linearGradient>

        {/* Pétalo 1 (Posterior / Superior) */}
        <linearGradient id="pvPetal1" x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#FFA400" />
          <stop offset="60%" stop-color="#FF6B00" />
          <stop offset="100%" stop-color="#FF4D00" />
        </linearGradient>

        {/* Pétalo 2 (Medio alto) */}
        <linearGradient id="pvPetal2" x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#FFBD00" />
          <stop offset="60%" stop-color="#FF8400" />
          <stop offset="100%" stop-color="#FF5900" />
        </linearGradient>

        {/* Pétalo 3 (Medio bajo) */}
        <linearGradient id="pvPetal3" x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#FFD600" />
          <stop offset="60%" stop-color="#FF9D00" />
          <stop offset="100%" stop-color="#FF6A00" />
        </linearGradient>

        {/* Pétalo 4 (Frontal / Inferior - amarillo dorado brillante) */}
        <linearGradient id="pvPetal4" x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#FFE838" />
          <stop offset="70%" stop-color="#FFB300" />
          <stop offset="100%" stop-color="#FF8C00" />
        </linearGradient>
      </defs>

      {/* Tarjeta contenedora con esquinas redondeadas suaves */}
      <rect width="100" height="100" rx="24" fill="url(#pvBgGrad)" />

      {/* Pétalos estilizados en abanico / llama */}
      {/* Pétalo 1: Superior derecho (más alto) */}
      <path
        d="M 32 68 C 27 50, 36 28, 52 17 C 55 15, 59 18, 57 22 C 53 36, 49 53, 76 67 C 65 74, 44 76, 32 68 Z"
        fill="url(#pvPetal1)"
      />

      {/* Pétalo 2: Central alto */}
      <path
        d="M 26 69 C 23 52, 29 36, 44 26 C 47 24, 50 27, 48 30 C 44 43, 43 57, 70 70 C 58 76, 38 77, 26 69 Z"
        fill="url(#pvPetal2)"
      />

      {/* Pétalo 3: Central bajo */}
      <path
        d="M 21 70 C 19 56, 25 44, 37 35 C 40 33, 43 36, 41 39 C 37 50, 38 62, 62 73 C 50 78, 32 78, 21 70 Z"
        fill="url(#pvPetal3)"
      />

      {/* Pétalo 4: Frontal inferior (dorado) */}
      <path
        d="M 17 71 C 16 62, 21 53, 30 46 C 33 44, 36 47, 34 50 C 30 58, 32 66, 52 75 C 39 79, 23 79, 17 71 Z"
        fill="url(#pvPetal4)"
      />
    </svg>
  );
}
