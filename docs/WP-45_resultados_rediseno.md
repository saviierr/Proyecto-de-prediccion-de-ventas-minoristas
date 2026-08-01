# WP-45 · Resultados — Rediseño Visual (Analítica Corporativa de Alta Densidad)

**Fecha de ejecución:** 2026-07-31
**Skill aplicada:** `design-taste-frontend` · Variance: 3 · Motion: 3 · Density: 8
**Resultado global:** ✅ **70/70 tests backend + 12/12 tests frontend**, build limpio, verificado en vivo contra la API real en las 3 pantallas con datos (Inicio, Predicción, Contexto), cero regresión de accesibilidad y cero cambio de datos.

---

## 1. Qué cambió (contrato C15)

- **Tipografía:** IBM Plex Sans (UI/texto) + IBM Plex Mono (todo número), autohospedadas vía `@fontsource`, sin `<link>` a Google Fonts.
- **Paleta:** `--brand-green` (#0F5132) como único acento en toda la app — corrige una inconsistencia real (azul en Inicio/Predicción vs. verde/amarillo en Contexto, introducida sin querer entre WP-40 y WP-44).
- **Densidad:** `.kpi-card`, `.result-card`, `.history-chart-card` dejaron de usar `box-shadow`/tarjetas flotantes; ahora se separan con líneas de 1px (`--hairline`), consistente con Density 8.
- **Numerales tabulares:** todo número visible (predicción, KPIs, ejes y tooltip del gráfico) usa `font-mono` + `tabular-nums`.
- **Gráfico:** `HistoryChart` restilizado con ejes/tooltip en mono, barras con menos redondeo, mismos datos reales de WP-44 (verificado que no cambió ni un valor).
- **Movimiento:** únicamente transiciones CSS de 120ms en hover/focus/active + un fundente de 150ms al llegar un resultado nuevo (`.result-enter`), respetando `prefers-reduced-motion`. Nada de librerías de animación nuevas.

## 2. Decisión de sistema de diseño (documentada en el plan, confirmada aquí)

Se descartó instalar `@carbon/react` (paquete oficial de IBM Carbon) y se construyó una estética inspirada en su lenguaje visual sobre el CSS nativo existente. Cero dependencias de UI nuevas más allá de las tipográficas (`@fontsource/ibm-plex-sans`, `@fontsource/ibm-plex-mono`).

## 3. Verificación en vivo contra la API real

| Pantalla | Verificado | Resultado |
|---|---|---|
| Inicio | Fuente IBM Plex Sans aplicada, nav activo en verde de marca | `bodyFont: "IBM Plex Sans"`, botón/nav en `rgb(15,81,50)` = `#0F5132` |
| Predicción | Predicción real (tienda 44, GROCERY I, 2017-08-16) | `6.671,22 unidades` — **idéntico** al valor de WP-33/41/42; número en IBM Plex Mono + `tabular-nums` confirmado por `getComputedStyle` |
| Contexto | Predicción + histórico real (tienda 1, GROCERY I) | `2.336` / `2.221` / `2.274` / `+5.2%` — **idénticos** a los valores de WP-44; `box-shadow: none` confirmado en los 3 contenedores de datos |

Sin errores de consola en ninguna de las 3 pantallas.

## 4. Accesibilidad — comparación contra la línea base (`docs/WP-45_a11y_baseline.md`)

| Check | Línea base (WP-41) | Post-rediseño |
|---|---|---|
| Labels asociados (4 campos del formulario) | 4/4 `hasAssociatedLabel: true` | 4/4 `hasAssociatedLabel: true` (sin cambio) |
| Contraste del acento principal sobre blanco | `--color-primary` 5.13:1 | `--brand-green` **9.36:1** (mejora) |
| Contraste texto blanco sobre botón primario | 5.13:1 | **9.36:1** (mejora) |
| Contraste nav activo sobre su fondo | 4.65:1 (`--color-primary-on-tint`) | **8.24:1** (`--brand-green` sobre `#e6f4ea`, mejora) |
| `Alert`/`DeltaBadge` sin depender solo del color | ícono + texto / flecha + signo | sin cambios, verificado intacto |

**Cero regresión — y el nuevo acento verde mejora los márgenes de contraste** frente al azul anterior.

## 5. Regresión completa

```
pytest tests/ -q          → 70 passed, 1 warning in 3.86s   (backend: sin cambios, sin tocar)
npx vitest run             → 2 test files, 12 tests, all passed
npm run build               → build en 498ms, sin errores
                               (bundle CSS sube a 16.35 kB por las fuentes IBM Plex vía @fontsource,
                               que despliega @font-face por subset de idioma con unicode-range —
                               el navegador solo descarga el subset latino que realmente usa la app)
```

## 6. Definition of Done — verificación final

- [x] `--brand-green` es el único acento visible en las 4 pantallas; `--color-primary` ya no se usa como color de acción.
- [x] IBM Plex Sans/Mono autohospedadas, sin `<link>` externo.
- [x] Cero `box-shadow` en contenedores de datos; separación por líneas de 1px (verificado en vivo).
- [x] Todo número visible usa `font-mono` + `tabular-nums` (verificado en vivo en Predicción y Contexto).
- [x] `HistoryChart` restilizado sin cambiar los datos que muestra (valores idénticos a WP-44).
- [x] Únicamente transiciones CSS discretas y motivadas; `prefers-reduced-motion` respetado.
- [x] Cero regresión de accesibilidad frente al snapshot de WP-45.0 — de hecho, mejora de contraste.
- [x] `npm run build`, `npx vitest run` (12/12) y `pytest tests/` (70/70) terminan sin error.
- [x] Ningún contrato de API ni IA de rutas cambió.

**WP-45 · Rediseño Visual → ✅ COMPLETADO**
