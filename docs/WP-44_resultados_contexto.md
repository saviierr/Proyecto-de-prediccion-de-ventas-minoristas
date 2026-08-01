# WP-44 · Resultados — Contexto Histórico (HU-03) + Upgrade Visual

**Fecha de ejecución:** 2026-07-31
**Resultado global:** ✅ **70/70 tests backend + 12/12 tests frontend**, build de producción limpio, HU-03 cerrada y verificada en vivo contra la API real.

---

## 1. Decisiones tomadas frente al plan original (`PLAN_WP44_CONTEXTO_HISTORICO.md`)

El plan llegó ya redactado (no se escribió en esta conversación). Antes de codear se auditó contra el estado real del repo y aparecieron 2 discrepancias, resueltas explícitamente:

### 1.1 Spark → pandas (confirmado por el usuario)

`lake/gold/gold_train` no existe en este checkout y PySpark no está instalado (`ModuleNotFoundError: No module named 'pyspark'`). En su lugar se usó `data/processed/train.parquet` — el mismo dato real (agregado, sin transformar) con el que se entrenó el modelo (WP-21/22), ya versionado en el repo.

Antes de proceder se verificó cobertura completa, para no dejar huecos que produjeran 404 sorpresa:

```
combinaciones tienda×familia presentes:            660 / 660 esperadas (mín. 1.653 obs. cada una)
combinaciones tienda×familia×día-de-semana:       4.620 / 4.620 esperadas (mín. 235 obs. cada una)
```

Se preguntó explícitamente al usuario cómo proceder (pandas vs. instalar PySpark y reconstruir Gold vs. otra opción); eligió **pandas sobre `train.parquet`**.

### 1.2 Código de referencia del frontend, adaptado no copiado

El plan advertía "verifica tres nombres antes de pegar" (`API_BASE`, `ApiError`, `predictOne`). Al verificar:

| Asumido en el plan | Real en el repo (WP-40/41) |
|---|---|
| `ApiError` exportado desde `api/predictApi.js` | `ApiError` vive en `api/client.js` |
| `Field` recibe `type`/`value`/`onChange` directamente | `Field` envuelve un hijo vía `cloneElement` (`<Field label="..."><input .../></Field>`) |
| `Select` recibe `<option>` como hijos | `Select` recibe un array `options={[{value, label}]}` |

`ContextoPage.jsx`, `HistoryChart.jsx`, `KpiCard.jsx` y `DeltaBadge.jsx` se escribieron usando los componentes reales, no el snippet literal del plan. También se reemplazaron los estilos inline del snippet por clases CSS en `global.css`, consistente con el resto del frontend (ningún otro componente del proyecto usa `style={{...}}`).

### 1.3 Contraste de `DeltaBadge` corregido antes de escribirlo

El plan usaba `--color-success`/`--color-danger` planos sobre un fondo `rgba(...,.10)`. WP-41 ya había encontrado y corregido este mismo patrón de contraste insuficiente (texto de estado sobre fondo tintado claro, <4.5:1 WCAG AA). `DeltaBadge` reutiliza directamente `--color-success-on-tint` / `--color-danger-on-tint` (los tokens ya corregidos en WP-41) en vez de reintroducir el mismo bug.

### 1.4 Tokens C14: solo aditivos

El plan proponía que C14 "amplía" C5 y listaba `--radius: 12px` como si reemplazara el `--radius: 8px` existente. Sobrescribir `--radius` global habría re-estilizado botones, inputs y alerts de Inicio/Predicción sin que nadie lo pidiera ni lo revisara — exactamente lo que la regla inviolable 5 del propio plan prohíbe ("no re-maquetes Inicio ni Predicción"). Se agregó `--radius-lg: 12px` como token nuevo, separado, usado solo en `KpiCard`/`HistoryChart`; `--radius` no se tocó.

---

## 2. Cobertura por checklist original de WP-44

| Requisito | Evidencia |
|---|---|
| `scripts/build_historical_avg.py` genera C12 | 660 y 4.620 filas respectivamente, 37 KB en total (< 1 MB) |
| `GET /history` implementa C13 | 200 con shape completo; 404 en español para combinaciones inexistentes |
| Tests del endpoint | `tests/test_wp44_history_endpoint.py`, 7 tests (incluye verificación cruzada contra pandas directo) |
| `getHistory()` en el cliente | `frontend/src/api/predictApi.js`, mismo patrón que `getMeta`/`predictOne` |
| `KpiCard` / `DeltaBadge` reutilizables | usados 3 veces (`KpiCard`) y 1 vez con lógica condicional (`DeltaBadge`) en `ContextoPage` |
| `/contexto` cierra HU-03 | verificado en vivo (sección 3) — predicción, promedio real, mediana, % de desviación, gráfico |
| Nivel visual (KPIs + gráfico, no formulario plano) | `kpi-row`, `HistoryChart` con `recharts`, tokens de marca C14 |
| Nav actualizado | texto "pendiente de un WP futuro" eliminado de `ContextoPage.jsx` |

---

## 3. Verificación en vivo, contra la API real

Con el backend corriendo y `/contexto` en el navegador, tienda 1 (Quito) + GROCERY I + 2017-08-16 + 10 en promoción:

```
PREDICCIÓN            2.336 unidades
PROMEDIO HISTÓRICO     2.221  (sobre 1.653 días reales)
MEDIANA HISTÓRICA      2.274
▲ +5.2% vs. promedio
```

Verificación cruzada: `avg_sales` real en `historical_avg.parquet` para (1, GROCERY I) = 2220.85 ≈ 2.221 mostrado ✓. `(2336 − 2220.85) / 2220.85 × 100 = 5.19% ≈ +5.2%` mostrado ✓. `n_obs` = 1653, coincide exactamente ✓.

Se confirmó programáticamente (vía JS, inspeccionando los `fill` de las barras del gráfico) que la barra resaltada en amarillo corresponde exactamente al día de la semana de la fecha elegida (2017-08-16 = miércoles = 4ª barra = "Mié"), y las 6 restantes quedan en verde de marca:

```
["var(--brand-green)","var(--brand-green)","var(--brand-green)","var(--brand-yellow)","var(--brand-green)","var(--brand-green)","var(--brand-green)"]
```

**Manejo de errores verificado también en Contexto** (mismo patrón que WP-42): se interceptó `fetch` en el navegador para simular un backend caído → `"Error: No se pudo conectar con el backend."`, sin estado de resultado inconsistente (el `result` anterior se limpia antes de reintentar).

### 3.1 Nota operativa: verificación con backend en puerto alterno

El proceso `uvicorn` de sesiones anteriores de esta conversación (WP-42) quedó huérfano en un namespace del sandbox que ni `taskkill` ni `Stop-Process` de Windows pueden ver ni terminar, ocupando el puerto 8000 con una versión del backend **sin** la ruta `/history`. Para no reportar una verificación falsa contra ese proceso viejo, se levantó un backend nuevo en el puerto 8001 y se apuntó el frontend temporalmente con `frontend/.env.development.local` (archivo `*.local`, ya cubierto por `.gitignore`, eliminado al terminar la verificación). No afecta la configuración de desarrollo real del proyecto (`VITE_API_BASE_URL=http://127.0.0.1:8000` en `.env.development` sigue intacto).

---

## 4. Bugs encontrados

**Ninguno nuevo en el código de este WP.** El único hallazgo fue el operativo de la sección 3.1 (proceso huérfano del sandbox), no un defecto del backend o frontend.

---

## 5. Salida de regresión completa

```
pytest tests/ -q          → 70 passed, 1 warning in 4.79s   (63 previos + 7 de /history)
npx vitest run             → 2 test files, 12 tests, all passed (sin cambios, no se tocó código ya probado)
npm run build               → build en 456ms, sin errores
                               (nota: bundle sube a ~595 KB por recharts; Vite advierte
                               sobre code-splitting — no se actuó, fuera de alcance de WP-44)
```

---

## 6. Definition of Done — verificación final

- [x] `scripts/build_historical_avg.py` produce los dos parquet de C12 (37 KB en total, < 1 MB).
- [x] `GET /history` devuelve 200 con el shape de C13 y 404 en español para combinaciones inexistentes.
- [x] `tests/test_wp44_history_endpoint.py` pasa (7/7) y `pytest tests/` completo sigue en verde (70/70).
- [x] `/contexto` deja de ser placeholder: predicción, promedio histórico real, % de desviación y gráfico semanal, verificado en vivo.
- [x] El % de desviación se calcula desde `avg_sales` real del backend, no un número inventado en el frontend.
- [x] Ningún nombre de campo técnico visible en la UI; errores en lenguaje humano.
- [x] Ninguna barra o etiqueta rotula como "real" un dato posterior a `max(train.date)` — el gráfico solo compara promedio histórico vs. predicción.
- [x] Texto "pendiente de un WP futuro" eliminado de `/contexto`.
- [x] `npm run build` y `pytest tests/` terminan sin error; flujo manual funciona con API real.

**WP-44 · Contexto Histórico (HU-03) → ✅ COMPLETADO**
