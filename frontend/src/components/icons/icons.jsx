/**
 * Réplica de los glifos SVG del prototipo (prototipo_ui_favorita.html):
 * trazos geométricos simples, un solo stroke-width, sin librería externa.
 * No son ilustraciones — son las mismas marcas mínimas del prototipo,
 * envueltas como componentes para no repetir el path en cada sitio de uso.
 */
function Svg({ children, ...props }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true" {...props}>
      {children}
    </svg>
  );
}

export function IconHome(props) {
  return (
    <Svg {...props}>
      <path d="M3 12l9-9 9 9M5 10v10h14V10" />
    </Svg>
  );
}

export function IconPredict(props) {
  return (
    <Svg {...props}>
      <path d="M3 3v18h18M7 14l4-4 3 3 5-6" />
    </Svg>
  );
}

export function IconContext(props) {
  return (
    <Svg {...props}>
      <path d="M3 3v18h18M8 17V9M13 17V5M18 17v-6" />
    </Svg>
  );
}

export function IconCompare(props) {
  return (
    <Svg {...props}>
      <rect x="3" y="4" width="7" height="16" rx="1" />
      <rect x="14" y="9" width="7" height="11" rx="1" />
    </Svg>
  );
}

export function IconStore(props) {
  return (
    <Svg {...props}>
      <path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-6h6v6" />
    </Svg>
  );
}

export function IconLogistics(props) {
  return (
    <Svg {...props}>
      <path d="M1 3h15v13H1zM16 8h4l3 3v5h-7M5.5 21a2 2 0 100-4 2 2 0 000 4zM18.5 21a2 2 0 100-4 2 2 0 000 4z" />
    </Svg>
  );
}

export function IconPurchasing(props) {
  return (
    <Svg {...props}>
      <path d="M6 2l1 5h10l1-5M4 7h16l-1.5 12H5.5zM9 12h6" />
    </Svg>
  );
}

export function IconTrendUp(props) {
  return (
    <Svg {...props}>
      <path d="M3 17l6-6 4 4 8-8" />
    </Svg>
  );
}

export function IconAlert(props) {
  return (
    <Svg {...props}>
      <path d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z" />
    </Svg>
  );
}

export function IconCheck(props) {
  return (
    <Svg {...props}>
      <path d="M20 6L9 17l-5-5" />
    </Svg>
  );
}
