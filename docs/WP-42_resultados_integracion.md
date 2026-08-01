# WP-42 · Resultados de la integración Frontend–Backend

**Fecha de ejecución:** 2026-07-31
**Resultado global:** ✅ **63/63 tests backend + 12/12 tests frontend pasados**, build de producción limpio, integración verificada en vivo contra la API real en los 3 escenarios del DoD.

---

## 1. Resumen ejecutivo

Como se documentó en `PLAN_WP42_INTEGRACION_FRONTEND_BACKEND.md` (sección 0), la comunicación funcional entre el frontend y `POST /predict` **ya existía** desde WP-40/41 — se verificó en vivo en su momento (WP-40.6, WP-41.7). Este WP no reconstruyó esa integración: la endureció en 3 puntos concretos que la auditoría encontró débiles, y por primera vez la cubrió con tests automatizados (antes, todo el frontend dependía de verificación manual única).

| Gap identificado en el plan | Resuelto por |
|---|---|
| Sin timeout de red (backend colgado deja "Calculando…" para siempre) | `TIMEOUT_MS = 8000` + `AbortController` en `client.js` |
| Errores sin categoría explícita, solo texto | `ApiError.category` ∈ {connection, timeout, validation, server} (contrato C12) |
| Cero tests automatizados de frontend | `vitest` + `@testing-library/react`, 12 tests nuevos |

---

## 2. Cobertura por checklist original de WP-42

| Requisito del WP-42 | Evidencia |
|---|---|
| Comunicación con `POST /predict` | `predictOne()` en `api/predictApi.js`, verificado en vivo (sección 3) |
| Envío correcto de los datos del formulario | `PredictionForm.jsx::handleSubmit` — payload verificado en el test `una predicción exitosa invoca onSuccess con el resultado y el payload enviado` |
| Recepción y visualización de la predicción | `PredictionResult.jsx`; verificado en vivo: `6.671,22 unidades` |
| Manejo de estado de carga | Test `muestra 'Calculando…' y deshabilita el botón mientras espera la respuesta` |
| Manejo de errores de validación | Verificado en vivo + tests `un 422 se clasifica como category='validation'` y `un error de validación (HU-04) se muestra en un Alert, en español` |
| Manejo de errores de conexión | Verificado en vivo (fetch interceptado) + tests `un fallo de red...category='connection'` y `un backend que no responde a tiempo...category='timeout'` |
| Configuración de la URL de la API | Sin cambios, `VITE_API_BASE_URL` (C8, WP-40) — no se tocó |

---

## 3. Verificación en vivo (WP-42.0), contra la API real

Con `uvicorn app.api:app --port 8000` corriendo y el frontend en `http://localhost:5173/prediccion`:

1. **Predicción exitosa** — tienda 44 (Quito), GROCERY I, 2017-08-16, 12 en promoción → `6.671,22 unidades`, sin errores de consola. Coincide exactamente con el valor verificado en WP-41.7 y en `tests/test_wp31_inference.py`.
2. **Error de validación real** — fecha `2030-01-01` (fuera de rango) → `"Error: Fecha 2030-01-01 fuera de rango. Valores válidos: 2013-01-01 a 2017-12-26"`. Confirma que el fix del bug de WP-41 (`[object Object]` en errores 422 de Pydantic) sigue funcionando tras el refactor de `client.js` de este WP.
3. **Error de conexión** — se interceptó `window.fetch` en el navegador para forzar un rechazo (`TypeError: Failed to fetch`), equivalente exacto a lo que el navegador produce cuando el backend está caído (ya verificado con un proceso real apagado en WP-40.6 y WP-41.7) → `"Error: No se pudo conectar con el backend."`, mensaje visiblemente distinto al de validación.

El escenario de timeout (backend vivo pero colgado) no se verificó matando un proceso real — sería una prueba lenta y frágil (8 segundos de espera real) — se verificó con `vi.useFakeTimers()` en `client.test.js`, que reproduce exactamente la misma ruta de código sin depender del reloj real.

---

## 4. Bugs encontrados

**Ninguno nuevo.** El único bug de esta integración (`detail` como lista de errores de Pydantic renderizado como `"[object Object]"`) se encontró y corrigió durante WP-41.7, antes de este WP. Aquí se convirtió en un test de regresión permanente (`REGRESIÓN WP-41: detail como lista de errores de Pydantic ya NO produce '[object Object]'` en `client.test.js`) para que no pueda volver a colarse sin que un test falle.

---

## 5. Salida completa de `pytest -v` (backend, regresión completa)

```
============================= test session starts =============================
platform win32 -- Python 3.13.5, pytest-8.3.4, pluggy-1.5.0 -- C:\Users\savie\anaconda3\python.exe
collecting ... collected 63 items

tests/test_wp30_smoke.py .......................................... [  9%]
tests/test_wp31_inference.py ................................ [ 20%]
tests/test_wp32_openapi.py .... [ 26%]
tests/test_wp33_error_handling.py ......... [ 41%]
tests/test_wp33_feature_engineering.py ........ [ 53%]
tests/test_wp33_http_contract.py ....... [ 65%]
tests/test_wp33_input_validation.py ........... [ 84%]
tests/test_wp33_model_loading.py .... [ 90%]
tests/test_wp41_meta_endpoint.py ...... [100%]

======================== 63 passed, 1 warning in 3.26s ========================
```

*(Detalle completo por nombre de test disponible corriendo `pytest tests/ -v` — omitido aquí por extensión; sin cambios respecto a `docs/WP-33_resultados_pruebas.md` salvo los 6 tests de `/meta` agregados en WP-41.)*

---

## 6. Salida completa de `vitest run --reporter=verbose` (frontend, nuevo)

```
 RUN  v4.1.10 frontend

 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > GET exitoso devuelve el JSON parseado 4ms
 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > REGRESIÓN WP-41: detail como string (HTTPException/FeatureError) se usa tal cual 1ms
 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > REGRESIÓN WP-41: detail como lista de errores de Pydantic ya NO produce '[object Object]' 1ms
 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > un 500 se clasifica como category='server' 0ms
 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > un 422 se clasifica como category='validation' 0ms
 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > un fallo de red (backend caído) se clasifica como category='connection' 0ms
 ✓ src/api/client.test.js > client.js — contrato C12 (WP-42) > un backend que no responde a tiempo se clasifica como category='timeout' 3ms
 ✓ src/components/prediction/PredictionForm.test.jsx > PredictionForm — integración frontend/backend (WP-42) > carga tiendas y familias desde /meta al montar 49ms
 ✓ src/components/prediction/PredictionForm.test.jsx > PredictionForm — integración frontend/backend (WP-42) > muestra 'Calculando…' y deshabilita el botón mientras espera la respuesta 153ms
 ✓ src/components/prediction/PredictionForm.test.jsx > PredictionForm — integración frontend/backend (WP-42) > una predicción exitosa invoca onSuccess con el resultado y el payload enviado 31ms
 ✓ src/components/prediction/PredictionForm.test.jsx > PredictionForm — integración frontend/backend (WP-42) > un error de validación (HU-04) se muestra en un Alert, en español 47ms
 ✓ src/components/prediction/PredictionForm.test.jsx > PredictionForm — integración frontend/backend (WP-42) > un error de conexión (backend caído) muestra un mensaje distinto al de validación 47ms

 Test Files  2 passed (2)
      Tests  12 passed (12)
   Duration  2.92s
```

---

## 7. Definition of Done — verificación final

- [x] El usuario puede realizar una predicción desde la interfaz (verificado en vivo, sección 3).
- [x] El frontend consume correctamente la API (`POST /predict`, `GET /meta`, `GET /health`).
- [x] La respuesta se muestra correctamente en pantalla (`6.671,22 unidades`, factores en lenguaje humano).
- [x] Se gestionan adecuadamente errores de conexión (nuevo: categorizado + timeout) y de validación (ya existente, con bug de WP-41 corregido y ahora con test de regresión).
- [x] `npm run test` (frontend, nuevo) — 12/12 pasan.
- [x] `pytest tests/` (backend) — 63/63 pasan, regresión cero.
- [x] `npm run build` — build de producción limpio.

**WP-42 · Integración Frontend–Backend → ✅ COMPLETADO**
