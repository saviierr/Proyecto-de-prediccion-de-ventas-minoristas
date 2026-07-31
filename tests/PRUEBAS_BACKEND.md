# Plan de Implementación — WP-33 · Pruebas del Backend

**Sprint:** 3 (cierre) → habilita Sprint 4
**Depende de:** WP-30 ✅, WP-31 ✅, WP-32 ✅
**Bloquea:** Sprint 4 completo (WP-40 a WP-43) — el frontend no debe empezar a consumir una API sin validar
**Referencia de contratos:** C1–C5 de `PLAN_MAESTRO_FaseIII_ML_UXUI.md`

---

## 0. Diagnóstico previo (estado real del repo, no el de la plantilla)

Antes de escribir un solo test nuevo, esto es lo que ya existe y funciona, verificado ejecutando la suite:

```
17 passed, 1 warning in 3.36s
tests/test_wp30_smoke.py      → 6 tests
tests/test_wp31_inference.py  → 7 tests
tests/test_wp32_openapi.py    → 4 tests
```

**Backend ya implementado** (no hay que construirlo, solo probarlo a fondo):
- `app/api.py` — FastAPI con `/health`, `/predict`, `/predict/batch`, lifespan que carga el modelo al arrancar.
- `app/schemas.py` — Pydantic v2 con validadores de tienda/familia/fecha (`field_validator`).
- `src/features.py` — `build_features()`, excepciones tipadas (`UnknownStoreError`, `UnknownFamilyError`, `DateOutOfRangeError`, todas heredan de `FeatureError`).
- `src/predict.py` — `load_model()` (cacheado con `lru_cache`, valida `feature_cols` contra `FEATURE_COLS`), `predict_one()`, `predict_batch()`.
- `models/model_final.joblib` (1.2 MB, dentro del límite de 100 MB de C3) y las 3 tablas de referencia en `data/reference/`.

**Lo que YA está cubierto por los tests existentes:**
- `/health` en estado sano (modelo cargado, 3 tablas presentes).
- `/predict` caso feliz + verificación de `features_used`.
- `/predict/batch` con 2 ítems.
- Errores 422: familia inválida, tienda inválida, fecha fuera de rango.
- `/docs`, `/redoc`, redirect de `/`, estructura del `openapi.json`.
- Paridad de features contra `data/processed/valid.parquet` (5 casos).

**Brechas reales frente al checklist que definiste para WP-33** (esto es lo que este plan cierra):

| # | Requisito del WP-33 | Estado actual | Falta |
|---|---|---|---|
| 1 | `GET /health` responde correctamente | ✅ caso sano | ❌ caso degradado (modelo no cargado / tabla de referencia ausente) nunca se prueba |
| 2 | `POST /predict` devuelve predicción válida | ✅ | ❌ no se valida el *shape* completo de la respuesta contra `PredictResponse` (tipos, rangos, `unit`) |
| 3 | Validación de entradas incorrectas | ✅ parcial (family/store/date) | ❌ `onpromotion` negativo, campos faltantes, tipos incorrectos, JSON malformado, batch con >10 ítems, batch vacío |
| 4 | Manejo adecuado de errores | ✅ parcial | ❌ 503 cuando el modelo no está cargado, 500 real (no solo documentado en OpenAPI), mensajes de error consistentes en español |
| 5 | Respuestas HTTP con códigos esperados | ✅ 200/422 | ❌ 404 (ruta inexistente), 405 (método no permitido), verificación explícita de 503/500 |
| 6 | Modelo y pipeline se cargan correctamente | ✅ indirecto vía `/health` | ❌ test unitario directo de `load_model()`: éxito, `FileNotFoundError` si falta el artefacto, `RuntimeError` si `feature_cols` no coincide con el contrato C2 |
| — | Evidencia y resultados documentados | ❌ no existe | Falta un reporte de ejecución guardado en el repo |

**Conclusión:** el backend funciona, pero el WP-33 tal como lo definiste no está cerrado — falta la batería de *pruebas negativas/adversariales* y la *documentación de evidencia*, que es justo lo que valida que la API "aguante" antes de que el frontend dependa de ella.

---

## 1. Alcance de este WP (subdivisión en tareas ejecutables)

### WP-33.1 · Tests de robustez de entrada
**Objetivo:** que ninguna entrada malformada llegue a `predict_one()` sin ser rechazada con un 422 claro.
**Archivo:** `tests/test_wp33_input_validation.py`
**Casos obligatorios:**
- `onpromotion` negativo → 422 (viola `ge=0` de Pydantic).
- Campo requerido faltante (`date`, `store_nbr`, `family`, `onpromotion` cada uno por separado) → 422.
- Tipo incorrecto (`store_nbr` como string no numérico, `date` con formato inválido "16-08-2017") → 422.
- JSON malformado / `Content-Type` incorrecto → 422 (FastAPI lo maneja nativo, pero hay que probarlo).
- `/predict/batch` con 11 ítems (excede `max_length=10` de C4) → 422.
- `/predict/batch` con lista vacía `{"items": []}` → definir comportamiento esperado (200 con `[]`, o 422) y **documentar la decisión**, no asumir.
- Payload con campos extra no declarados → verificar que Pydantic los ignora sin romper (comportamiento por defecto) o los rechaza, según config actual.

### WP-33.2 · Tests de estados degradados y manejo de errores
**Objetivo:** simular fallos reales sin tocar el modelo de producción.
**Archivo:** `tests/test_wp33_error_handling.py`
**Casos obligatorios:**
- `/health` cuando `model_loaded = False` (monkeypatch de la variable global en `app.api`, no eliminar el archivo real).
- `/predict` cuando el modelo no está cargado → 503 con mensaje en español.
- Forzar una excepción no controlada dentro de `predict_one` (monkeypatch de `src.predict.predict_one` para lanzar `Exception` genérica) y verificar que `/predict` responde 500 sin exponer traceback interno al cliente.
- Verificar que `FeatureError` y sus subclases siempre devuelven 422 (ya cubierto parcialmente, aquí se completa con `DateOutOfRangeError` disparado directamente vía `build_features`, no solo vía Pydantic).

> Nota de honestidad técnica (regla dura del plan maestro, sección 2): estos tests usan `monkeypatch`/`unittest.mock` para simular fallos, **no** generan datos sintéticos de negocio. Esto es distinto a "inventar datos" — es la técnica estándar para probar rutas de error sin dañar el estado real.

### WP-33.3 · Tests de contrato HTTP
**Objetivo:** verificar que la API respeta la semántica HTTP más allá de los casos felices.
**Archivo:** `tests/test_wp33_http_contract.py`
**Casos obligatorios:**
- `GET /ruta-inexistente` → 404.
- `GET /predict` (método no permitido, el endpoint es POST) → 405.
- `DELETE /health` → 405.
- Verificar `Content-Type: application/json` en todas las respuestas 200 de `/predict` y `/predict/batch`.
- Validar el *shape* completo de `PredictResponse` (todas las claves de `FeaturesUsed` presentes con el tipo correcto) usando el propio schema Pydantic para deserializar la respuesta, no solo `assert "key" in data`.

### WP-33.4 · Verificación aislada de carga del modelo y pipeline
**Objetivo:** probar `load_model()` fuera del ciclo de vida de FastAPI, como unidad independiente.
**Archivo:** `tests/test_wp33_model_loading.py`
**Casos obligatorios:**
- Carga exitosa: `load_model()` devuelve dict con claves `model`, `feature_cols`, `categorical`, `metrics`, `version` (contrato C3).
- `feature_cols` cargado coincide exactamente (orden incluido) con `FEATURE_COLS` de `src/config.py`.
- Simular artefacto ausente: monkeypatch de `MODEL_PATH` a una ruta que no existe → `FileNotFoundError` con mensaje explícito (ya está en el código, falta el test).
- Simular contrato roto: cargar un dict con `feature_cols` distinto → `RuntimeError` (ya está en el código, falta el test).
- Nota: `load_model()` usa `@lru_cache(maxsize=1)`; los tests que monkeypatchean rutas deben limpiar el caché (`load_model.cache_clear()`) antes y después, o contaminan el resto de la suite.

### WP-33.5 · Ejecución completa, evidencia y corrección de errores
**Objetivo:** consolidar todo lo anterior en un entregable verificable.
**Acciones:**
1. Ejecutar la suite completa: `pytest tests/ -v --tb=short`.
2. Si algún test nuevo falla por un bug real en `app/api.py`, `app/schemas.py`, `src/features.py` o `src/predict.py` (no por el test mal escrito) → corregir el código fuente, no relajar el test.
3. Generar reporte de cobertura: `pytest tests/ --cov=app --cov=src --cov-report=term-missing`.
4. Guardar evidencia en `docs/WP-33_resultados_pruebas.md`: salida completa de `pytest -v`, tabla resumen (total de tests, pasados, fallidos, cobertura %), y lista de bugs encontrados + cómo se corrigieron (o "ninguno" si no aplica).

---

## 2. Entregables (mapeados 1:1 a lo que pediste)

| Entregable solicitado | Cómo se cumple |
|---|---|
| Evidencias de las pruebas realizadas | Salida de `pytest -v` capturada en `docs/WP-33_resultados_pruebas.md` |
| Resultados documentados | Tabla resumen + cobertura en el mismo documento |
| Corrección de errores encontrados | Commits separados por bug, referenciados en el documento de resultados |

---

## 3. Definition of Done (verificable, no solo enunciado)

El WP-33 se considera completo cuando, ejecutando `pytest tests/ -v` desde la raíz del repo:

- [ ] Los 17 tests existentes (WP-30/31/32) siguen pasando (regresión cero).
- [ ] Los ~20 tests nuevos de WP-33.1 a WP-33.4 pasan.
- [ ] `GET /health` está probado en estado sano **y** degradado.
- [ ] `POST /predict` está probado con al menos 6 variantes de entrada inválida distintas.
- [ ] Se verifican explícitamente los códigos 200, 404, 405, 422, 500 y 503 (no solo se documentan en OpenAPI — se disparan y se comprueba el código real).
- [ ] `load_model()` tiene test unitario propio, incluyendo sus dos rutas de error.
- [ ] `docs/WP-33_resultados_pruebas.md` existe con evidencia real de ejecución (no texto redactado a mano).
- [ ] Cualquier bug encontrado durante las pruebas está corregido y el test que lo detectó queda como regresión permanente.
- [ ] `python -m pytest tests/` devuelve exit code 0.

Solo entonces el backend queda "listo para ser consumido por el frontend del Sprint 4" (WP-40/WP-41).

---

## 4. Secuencia sugerida

```
WP-33.1 (validación entrada) ──┐
WP-33.2 (errores/degradado)    ├──→ WP-33.5 (ejecución + evidencia + fixes) ──→ WP-33 ✅ ──→ Sprint 4
WP-33.3 (contrato HTTP)        │
WP-33.4 (carga de modelo)  ────┘
```

WP-33.1 a WP-33.4 son independientes entre sí (se pueden ejecutar/escribir en paralelo o en cualquier orden). WP-33.5 depende de que las cuatro anteriores existan.

---

## 5. Prompt base para el modelo ejecutor

Anteponer esto a cada prompt de subtarea (consistente con la sección 6 del plan maestro):

```
Eres un ingeniero de backend escribiendo pruebas para una API ya construida y funcionando.

CONTEXTO DEL PROYECTO
API FastAPI de predicción de ventas (Favorita). Endpoints: GET /health, POST /predict,
POST /predict/batch. Contratos ya congelados: C2 (17 features), C3 (artefacto .joblib),
C4 (JSON de la API). Los archivos app/api.py, app/schemas.py, src/features.py,
src/predict.py YA EXISTEN y funcionan — no se reescriben, solo se prueban.
Suite existente: tests/test_wp30_smoke.py, test_wp31_inference.py, test_wp32_openapi.py
(17 tests, todos pasan). No los dupliques ni los rompas.

REGLAS INVIOLABLES
1. No generes datos sintéticos de negocio (ventas, tiendas, familias inventadas).
   Usar monkeypatch/mock para simular fallos técnicos SÍ está permitido y es lo esperado.
2. No cambies contratos (C2, C3, C4) ni nombres de columnas/rutas.
3. Si un test nuevo revela un bug real en el código fuente, repórtalo explícitamente
   antes de corregirlo — no lo arregles en silencio dentro del mismo commit del test.
4. RANDOM_SEED = 42 si algún test requiere determinismo.
5. Todo resultado que se documente en docs/WP-33_resultados_pruebas.md debe venir
   de una ejecución real de pytest, no de memoria.
6. Limpia el estado global (lru_cache, monkeypatch) al final de cada test para no
   contaminar los tests siguientes.

ENTREGABLE
Código de test completo y ejecutable con pytest, comentarios en español donde el
porqué no sea obvio. Al final, lista cómo se cumple cada criterio de aceptación (DoD).

PAQUETE DE TRABAJO:
<aquí va el prompt específico de WP-33.1 / WP-33.2 / WP-33.3 / WP-33.4 / WP-33.5>
```

---

## 6. Riesgos específicos de este WP

| Riesgo | Mitigación |
|---|---|
| Los tests de estado degradado dejan el `lru_cache` de `load_model()` o las variables globales de `app.api` contaminadas para tests posteriores | Usar `monkeypatch` (se revierte automático al final de cada test) en vez de asignación directa; llamar `load_model.cache_clear()` en un fixture con `yield` |
| Simular un 500 real sin querer rompe el `TestClient` o deja el proceso en mal estado | Monkeypatchear a nivel de función (`src.predict.predict_one`), no a nivel de proceso/servidor |
| El reporte de evidencia se redacta a mano y queda desincronizado de la ejecución real | Generar el `.md` a partir de la salida real de `pytest -v` (copiar/pegar la salida de terminal, no reescribirla) |
| Se decide el comportamiento de `/predict/batch` con lista vacía sin documentarlo | WP-33.1 exige documentar explícitamente la decisión tomada, no solo el test |
