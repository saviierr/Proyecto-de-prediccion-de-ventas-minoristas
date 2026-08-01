# WP-51 · Plan de Despliegue

**Sprint:** 5 — Despliegue y Cierre
**Depende de:** WP-50 (backend y frontend dockerizados, `docker-compose.yml`, verificado en local)
**Estado:** Plan — pendiente de ejecución

---

## 1. Objetivo

Publicar el backend (FastAPI) y el frontend (React + Vite servido por nginx) —
ambos ya dockerizados en WP-50 — en URLs públicas accesibles desde cualquier
dispositivo fuera de la red del equipo, y verificar que el flujo completo de una
predicción funciona en ese entorno real.

## 2. Plataforma elegida: Render

Se usa **Render** (ya sugerido como opción en el Plan Maestro, WP-43 original)
porque:

- Tiene un **free tier real** sin necesidad de mantener una tarjeta activa para
  usarlo (a diferencia de Fly.io, que exige verificación con tarjeta incluso en
  el tier gratuito).
- Despliega **directamente desde un `Dockerfile`** del repo — no requiere
  reescribir nada como buildpacks; los `Dockerfile` de WP-50 se usan tal cual.
- Se conecta al repo de GitHub (`saviierr/Proyecto-de-prediccion-de-ventas-minoritas`,
  ya público) y redeploya automáticamente en cada push, cumpliendo el espíritu de
  "reproducible" que pide el plan.
- Da **HTTPS gratis** por defecto en el subdominio `*.onrender.com`.

**Limitación a documentar (no bloquea el DoD):** en el plan free, cada servicio
se "duerme" tras ~15 min sin tráfico y la primera petición tras ese período tarda
hasta ~50s en responder (cold start). Es aceptable para un proyecto académico;
se documenta en la sección 6.

Se despliegan **dos servicios Web independientes** (no se usa `docker-compose.yml`
en Render — cada servicio se construye desde su propio `Dockerfile`):

| Servicio | Dockerfile | Root Directory en Render |
|---|---|---|
| `favorita-backend` | `Dockerfile` (raíz) | `.` |
| `favorita-frontend` | `frontend/Dockerfile` | `frontend` |

---

## 3. Cambios de código necesarios antes de desplegar

Estos tres cambios son requisitos técnicos de Render, no decisiones de diseño —
sin ellos el despliegue no funciona o queda inseguro.

### 3.1 🔴 Bloqueante — CORS solo permite `localhost`

`app/api.py` (líneas 98–104) tiene hoy:
```python
allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
```
Esto fue correcto para WP-50 (Docker en el mismo host), pero **bloqueará** al
frontend desplegado (`https://favorita-frontend.onrender.com`) para llamar a la
API — el navegador cortará las peticiones por CORS.

**Corrección:** leer los orígenes permitidos desde una variable de entorno
`CORS_ALLOWED_ORIGINS` (lista separada por comas), con los valores de desarrollo
como default para no romper WP-50/local:

```python
import os

_default_origins = "http://localhost:5173,http://127.0.0.1:5173"
allow_origins = os.getenv("CORS_ALLOWED_ORIGINS", _default_origins).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```
Se elimina `allow_origin_regex` (era un ajuste para puertos aleatorios de Vite en
local; en producción el origen del frontend es una URL fija y conocida).

### 3.2 Backend — escuchar en el puerto que asigna Render

Render inyecta la variable `PORT` en runtime y espera que el proceso escuche ahí
(no siempre es 8000). El `CMD` actual del `Dockerfile` raíz usa forma exec
(`["uvicorn", ...]`), que no expande variables de entorno. Cambiar a forma shell:

```dockerfile
CMD uvicorn app.api:app --host 0.0.0.0 --port ${PORT:-8000}
```
Con el default `:-8000` esto sigue funcionando igual en local/WP-50 (Render no
está presente ahí, así que cae al 8000 de siempre).

### 3.3 Frontend — nginx debe escuchar en el puerto que asigna Render

`frontend/nginx.conf` hoy tiene `listen 80;` fijo. La imagen oficial
`nginx:alpine` soporta sustituir variables de entorno en archivos de
configuración automáticamente si se colocan como *template*. Cambios:

- Mover `frontend/nginx.conf` → `frontend/nginx.conf.template`, con
  `listen ${PORT};` en vez de `listen 80;`.
- En `frontend/Dockerfile`, copiar el archivo a
  `/etc/nginx/templates/default.conf.template` (el entrypoint oficial de la
  imagen genera `/etc/nginx/conf.d/default.conf` sustituyendo `${PORT}` al
  arrancar el contenedor) y fijar `ENV PORT=80` como default para que
  `docker-compose.yml` (WP-50, donde Render no define `PORT`) siga sirviendo en
  el puerto 80 sin cambios.

Ninguno de estos tres cambios afecta el comportamiento ya verificado en WP-50 —
los tres tienen fallback a los valores actuales cuando `PORT`/`CORS_ALLOWED_ORIGINS`
no están definidos, que es exactamente el caso de `docker compose up` en local.

---

## 4. Pasos de despliegue (Render Dashboard)

1. **Conectar el repositorio:** en [render.com](https://render.com), crear cuenta
   (o iniciar sesión) y conectar la cuenta de GitHub, autorizando acceso al repo
   `Proyecto-de-prediccion-de-ventas-minoritas`. *(Paso manual — requiere login/OAuth
   del usuario, no se puede automatizar).*

2. **Crear el Web Service del backend:**
   - New → Web Service → seleccionar el repo.
   - Runtime: `Docker`. Root Directory: `.` (raíz). Dockerfile Path: `./Dockerfile`.
   - Instance Type: `Free`.
   - Health Check Path: `/health` (usa el endpoint ya existente).
   - Environment Variables: `CORS_ALLOWED_ORIGINS` se deja vacío por ahora (se
     completa en el paso 5, cuando exista la URL del frontend).
   - Create Web Service → esperar el primer build/deploy.
   - Anotar la URL pública generada, ej. `https://favorita-backend.onrender.com`.

3. **Verificar el backend antes de continuar:**
   ```bash
   curl https://favorita-backend.onrender.com/health
   ```
   Debe responder `"status": "ok"`, `"model_loaded": true` y las 3 tablas de
   referencia en `true` — igual que en la verificación local de WP-50.

4. **Crear el Web Service del frontend:**
   - New → Web Service → mismo repo.
   - Runtime: `Docker`. Root Directory: `frontend`. Dockerfile Path: `./Dockerfile`.
   - Instance Type: `Free`.
   - Docker Build Args: `VITE_API_BASE_URL` = la URL del backend del paso 2
     (ej. `https://favorita-backend.onrender.com`). **Importante:** como `VITE_*`
     se hornea en build-time (igual que en WP-50), si se cambia la URL del backend
     después hay que forzar un rebuild del frontend, no basta con reiniciar.
   - Create Web Service → esperar el build/deploy.
   - Anotar la URL pública, ej. `https://favorita-frontend.onrender.com`.

5. **Cerrar el círculo de CORS:** volver al servicio `favorita-backend` → Environment
   → editar `CORS_ALLOWED_ORIGINS` = `https://favorita-frontend.onrender.com`
   (sin barra final) → Save Changes (esto dispara un redeploy automático del backend).

---

## 5. Variables de entorno de producción (resumen)

| Servicio | Variable | Valor | Origen |
|---|---|---|---|
| `favorita-backend` | `PORT` | *(la fija Render automáticamente)* | Render |
| `favorita-backend` | `CORS_ALLOWED_ORIGINS` | `https://favorita-frontend.onrender.com` | Manual, paso 5 |
| `favorita-frontend` | `PORT` | *(la fija Render automáticamente)* | Render |
| `favorita-frontend` (build arg) | `VITE_API_BASE_URL` | `https://favorita-backend.onrender.com` | Manual, paso 4 |

No se necesitan credenciales de base de datos ni claves de API externas: el
modelo y los parquet de referencia ya viajan dentro de la imagen (WP-50), así que
no hay secretos que gestionar en este WP.

---

## 6. Verificación (Definition of Done)

Checklist a ejecutar y registrar (capturas o salida de `curl`) una vez desplegado:

- [ ] `curl https://favorita-backend.onrender.com/health` → `200 OK`,
      `model_loaded: true`.
- [ ] Abrir `https://favorita-frontend.onrender.com` en un navegador — carga la
      SPA sin errores 404 en las rutas internas (`/prediccion`, `/comparacion`,
      `/contexto`), replicando la prueba de fallback de nginx ya hecha en WP-50.
- [ ] Consola del navegador sin errores CORS al cargar `/prediccion` (confirma
      que `CORS_ALLOWED_ORIGINS` quedó bien configurado).
- [ ] Flujo completo de una predicción real: elegir tienda + familia + fecha +
      promoción → `Predecir` → la respuesta debe incluir la venta estimada y el
      contexto histórico (igual que la prueba ya realizada en WP-50 con la tienda
      1 / GROCERY I / 2017-08-15, ahora contra las URLs públicas).
- [ ] Repetir la prueba anterior **desde un dispositivo fuera de la red del
      equipo** (celular con datos móviles, o pedirle a un tercero que abra la
      URL) — es la prueba real de "URL pública", no solo "puerto accesible en mi
      máquina".
- [ ] Actualizar `README.md` con las URLs públicas finales (sección nueva
      "Despliegue en producción"), como ya lo hace WP-53 para el cierre del repo.

---

## 7. Riesgos

| # | Riesgo | Mitigación |
|---|---|---|
| Cold start del free tier (~50s) puede parecer un error durante la demo en vivo | Hacer un `curl /health` unos minutos antes de la defensa para "despertar" ambos servicios |
| Build falla en Render por RAM insuficiente (free = 512 MB) al instalar `scikit-learn`/`lightgbm`/`pandas` | Ya se validó que la imagen instala y arranca en un contenedor Linux estándar (WP-50); si falla por RAM en build, subir temporalmente a un plan de pago solo durante el build no es necesario — el `pip install` no es intensivo en RAM, es más un riesgo de build de `frontend` (Vite) que del backend |
| Se olvida actualizar `CORS_ALLOWED_ORIGINS` o `VITE_API_BASE_URL` tras un cambio de nombre de servicio | Documentar ambos valores en este archivo y en `README.md` como fuente de verdad |

---

## 8. Apéndice — `render.yaml` (opcional, Infrastructure as Code)

Una vez validado el flujo manual de la sección 4, se puede congelar la
configuración en un archivo `render.yaml` en la raíz del repo para que ambos
servicios se creen con un clic desde "New Blueprint Instance" en futuros
redespliegues (por ejemplo, si se necesita recrear el entorno desde cero):

```yaml
services:
  - type: web
    name: favorita-backend
    runtime: docker
    dockerfilePath: ./Dockerfile
    dockerContext: .
    plan: free
    healthCheckPath: /health
    envVars:
      - key: CORS_ALLOWED_ORIGINS
        value: https://favorita-frontend.onrender.com

  - type: web
    name: favorita-frontend
    runtime: docker
    dockerfilePath: ./frontend/Dockerfile
    dockerContext: ./frontend
    plan: free
    envVars:
      - key: VITE_API_BASE_URL
        value: https://favorita-backend.onrender.com
```

Este archivo es opcional y no forma parte del DoD de WP-51 — se deja documentado
para no repetir la configuración manual si el equipo necesita recrear los
servicios más adelante.
