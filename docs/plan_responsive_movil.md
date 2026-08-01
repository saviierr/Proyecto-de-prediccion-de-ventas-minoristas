# Plan de implementación — Responsive móvil (Comparación y formularios)

**Alcance:** exclusivamente la sección de Comparación multi-tienda y los
formularios (Predicción y Comparación) en viewports de celular (~375–430px).
No toca Inicio, Contexto, ni ningún otro apartado.

---

## 1. Diagnóstico (medido en el navegador a 375×812, no solo leído en el CSS)

`frontend/src/styles/global.css` (1042 líneas) tiene un único breakpoint,
`@media (max-width: 900px)` (líneas 983–1036). Ahí `.form-grid` y
`.compare-form__row` colapsan de sus columnas de escritorio a **2 columnas**
— pero nunca a 1, ni siquiera en un teléfono de 375px de ancho.

Medido en vivo en `/prediccion` y `/comparacion` a 375px:

| Elemento | Ancho de la caja | Ancho que necesita su contenido | Resultado |
|---|---|---|---|
| `<select>` Familia (Predicción) | 133px | 170px | texto cortado dentro del control |
| `<select>` Tienda (Predicción) | 133px | 168px | texto cortado |
| `<select>` Familia (Comparación) | 133px | 170px | texto cortado |
| Campo Fecha (con hint "Entre… y…") | 135px | — | el hint se parte en 2 líneas, descuadra la fila |

Esto es lo que se percibe como "los formularios se juntan entre sí": no hay
overlap real de elementos (el grid no lo permite), pero 2 columnas de ~135px
son demasiado angostas para un `<select>` con textos como "Selecciona una
familia" o nombres de ciudades — el contenido queda apretado y cortado.

**Tabla de resultados de Comparación** (`ComparacionPage.jsx`, líneas
162–195): `table { width: 100% }` (global.css:703) con 5 columnas (`#`,
`Tienda`, `Demanda esperada`, `Unidades`, `vs. promedio`, cada `td`/`th` con
`padding: 13px 14px`). Ningún ancestro (`.chart-wrap`, `.card`) define
`overflow-x`, así que en un viewport de 375px la tabla fuerza su ancho
mínimo de contenido por encima del viewport y **empuja todo `.content` a
desbordarse horizontalmente** — exactamente el "se sale del cuadro
principal" que describes. Es consistente con el código; no se pudo forzar el
submit del formulario en el navegador automatizado a 375px para capturarlo
en vivo, pero el mecanismo (tabla ancha sin contenedor de scroll) es
inequívoco leyendo el CSS.

---

## 2. Enfoque

Dos cambios, ambos acotados a lo que reportaste — nada de rediseño general.

### 2.1 Nuevo breakpoint para teléfonos en `frontend/src/styles/global.css`

Agregar `@media (max-width: 560px)` **después** del bloque de 900px
existente (línea 1036), que:

- Colapsa `.form-grid` y `.compare-form__row` a **1 columna** (en vez de las
  2 que fuerza el breakpoint de 900px), para que cada campo use el ancho
  completo disponible.
- Reduce el padding de `.panel` y `.chart-wrap` (de `26px 28px`/`24px 28px` a
  algo como `18px`), para recuperar espacio horizontal en pantallas
  angostas sin tocar el diseño de escritorio/tablet.
- No toca `.hero`, `.kpis`, `.readout` ni ningún otro bloque fuera de
  formularios — esos ya colapsan razonablemente en el breakpoint de 900px
  existente y no fueron parte de tu reporte.

Ejemplo del bloque a agregar (valores exactos a ajustar durante la
implementación, verificando visualmente):

```css
@media (max-width: 560px) {
  .form-grid,
  .compare-form__row {
    grid-template-columns: 1fr;
  }

  .panel {
    padding: var(--space-3);
  }

  .chart-wrap {
    padding: var(--space-3);
  }
}
```

### 2.2 Contenedor de scroll horizontal para la tabla de Comparación

En `frontend/src/routes/ComparacionPage.jsx` (línea 162), envolver el
`<table>` existente en un `<div className="table-scroll">`:

```jsx
<div className="table-scroll">
  <table>
    {/* ...contenido actual sin cambios... */}
  </table>
</div>
```

Y en `global.css`, junto a las reglas de `table` (línea ~703), agregar:

```css
.table-scroll {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}
```

Con esto, si la tabla no cabe en 375px, el scroll queda **contenido dentro
de su propia caja** (el usuario desliza la tabla) en vez de romper el ancho
de toda la página. Es el patrón estándar para tablas responsive y es el
cambio mínimo posible: una clase nueva, sin tocar la estructura de columnas
ni los datos.

---

## 3. Archivos a modificar

| Archivo | Cambio |
|---|---|
| `frontend/src/styles/global.css` | Nuevo breakpoint `max-width: 560px` (§2.1) + regla `.table-scroll` (§2.2) |
| `frontend/src/routes/ComparacionPage.jsx` | Envolver el `<table>` en `<div className="table-scroll">` |

No se toca ningún componente de backend, ningún otro `route/`, ni el resto
del design system (tokens, colores, tipografía).

---

## 4. Verificación

1. `docker compose up --build` (o `npm run dev`) y abrir el Browser pane con
   viewport 375×812 (iPhone SE/mini) y 414×896 (teléfono grande).
2. `/prediccion`: confirmar que Fecha, Tienda, Familia, Promoción y el botón
   quedan en una sola columna, cada `<select>` con su texto completo visible
   (sin corte), sin overlap.
3. `/comparacion`: mismo chequeo en el formulario superior; luego completar
   una comparación real y confirmar que la tabla de resultados se puede
   desplazar horizontalmente **dentro de su tarjeta** sin que
   `document.documentElement.scrollWidth` supere el ancho del viewport (hoy
   ya se usa este chequeo por consola en las pruebas anteriores del
   proyecto).
4. Repetir en viewport de escritorio (1280px) para confirmar que no hay
   regresión visual respecto al diseño actual ya aprobado.
5. `npx vitest run` en `frontend/` — no debería verse afectado (son cambios
   de CSS/estructura de presentación, no de lógica), pero se corre para
   confirmar que sigue en verde.
