# Predicción de Ventas Minoristas con Big Data y Machine Learning

Un proyecto que anticipa cuánto se venderá en cada tienda para ayudar a decidir
mejor las compras, el inventario y el reabastecimiento.

---

## Índice

1. [Accede a la aplicación](#accede-a-la-aplicación)
2. [Información del proyecto](#información-del-proyecto)
3. [¿Qué problema resuelve?](#qué-problema-resuelve)
4. [¿Con qué datos trabaja?](#con-qué-datos-trabaja)
5. [Arquitectura de la solución](#arquitectura-de-la-solución)
6. [Tecnologías principales](#tecnologías-principales)
7. [Requisitos del sistema](#requisitos-del-sistema)
8. [Estructura del repositorio](#estructura-del-repositorio)
9. [Preparación de variables de entorno](#preparación-de-variables-de-entorno)
10. [Comandos de construcción](#comandos-de-construcción)
11. [Inicio y detención de los servicios](#inicio-y-detención-de-los-servicios)
12. [Almacenamiento de datos (en lugar de base de datos)](#almacenamiento-de-datos-en-lugar-de-base-de-datos)
13. [Ejemplos de solicitudes a la API](#ejemplos-de-solicitudes-a-la-api)
14. [Manual de uso de la interfaz](#manual-de-uso-de-la-interfaz)
15. [Errores frecuentes y soluciones](#errores-frecuentes-y-soluciones)
16. [Cómo reproducir el entrenamiento del modelo](#cómo-reproducir-el-entrenamiento-del-modelo)
17. [Estado del proyecto](#estado-del-proyecto)

---

## Accede a la aplicación

No hace falta instalar nada para probarla — está publicada y funcionando:

- **Aplicación (frontend):** https://proyecto-de-prediccion-de-ventas-07ek.onrender.com
- **API (documentación interactiva):** https://proyecto-de-prediccion-de-ventas.onrender.com/docs

> **Nota:** el plan gratuito de Render "duerme" el servicio tras un rato sin
> uso. Si la primera predicción tarda hasta un minuto en responder, es
> normal — el servidor se está despertando. Las siguientes son inmediatas.

---

## Información del proyecto

- **Institución:** Universidad Internacional del Ecuador (UIDE)
- **Tema:** Predicción de Ventas Minoristas
- **Asignaturas interdisciplinarias:**
  1. Prácticas y Herramientas de Big Data
  2. Machine Learning
  3. UX/UI

- **Equipo docente:**
  | Asignatura | Docente |
  | :--- | :--- |
  | Big Data | Ing. Diego Fernando Pinto Orellana |
  | Machine Learning | Byron Rafael Acaro Jaramillo |
  | UX/UI | Kerly Paulina Guaman |

**Integrantes:**
- Marlon Savier Torres Soto  
- Anderson Michael Calva Vivanco  

---

## ¿Qué problema resuelve?

Las cadenas de supermercados enfrentan un reto diario: no saben con certeza
cuánto van a vender. Si piden de más, el producto se acumula y algunos se echan
a perder. Si piden de menos, las perchas quedan vacías y se pierden ventas.

Este proyecto usa el historial de ventas de la **Corporación Favorita** para
aprender de sus patrones y estimar la demanda futura de cada familia de productos
en cada tienda. Con esa estimación, tres perfiles de trabajadores toman mejores
decisiones:

- **El gerente de tienda** ajusta cuánto pedir cada día.
- **El analista de logística** distribuye el stock entre sucursales antes de que
  falte.
- **El jefe de compras** negocia con proveedores el volumen correcto.

---

## ¿Con qué datos trabaja?

**Dataset:** Store Sales - Time Series Forecasting  
**Fuente:** Kaggle — competencia oficial de la Corporación Favorita  
**Enlace:** https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data

Son más de **3 millones de registros** históricos de ventas de tiendas en
Ecuador, enriquecidos con información de contexto: qué días fueron feriados, si
había promociones activas y cómo variaba el precio del petróleo (un factor que
influye en el consumo de una economía dolarizada).

> **Nota:** los archivos originales no se incluyen en el repositorio por su tamaño
> y por las políticas de Kaggle. Para reproducir el proyecto desde cero (no para
> usar la aplicación, que ya trae su modelo listo), deben descargarse desde el
> enlace oficial.

---

## Arquitectura de la solución

```text
   Persona usando la app
          │
          ▼
   Frontend (React)  ──── lo que se ve en el navegador: formularios,
          │                gráficos, resultados
          ▼
   API (FastAPI)     ──── recibe la solicitud, valida los datos y busca
          │                la información de apoyo que hace falta
          ▼
   Modelo entrenado  ──── LightGBM, ya entrenado de antemano; calcula
   (LightGBM)              la venta estimada
          │
          ▼
   Datos de apoyo    ──── tablas Parquet con las tiendas, los feriados
   (tiendas, feriados,     y el precio del petróleo, para no pedirle esos
    petróleo)               datos a la persona que usa la app
          │
          ▼
   Respuesta con la venta estimada, de vuelta al navegador
```

**Puntos clave del diseño:**

- La persona que usa la app **solo llena 4 datos** (tienda, familia, fecha y promoción). El resto de la información (ciudad, clima económico, feriado, etc.) la calcula la API sola.
- El frontend y la API son **dos piezas separadas** que se comunican por HTTP.
- El modelo **ya viene entrenado** dentro del proyecto (`models/model_final.joblib`). La aplicación no entrena nada en vivo.
- **Todo corre dentro de contenedores Docker**, tanto en local como en producción.

---

## Tecnologías principales

**Datos y modelo:**
Python · Apache Spark (PySpark) · Spark SQL · pandas · scikit-learn ·
LightGBM · Jupyter Notebook

**Aplicación:**
FastAPI (API) · React + Vite (interfaz) · nginx (sirve la interfaz ya
construida)

**Empaquetado y publicación:**
Docker y Docker Compose · Render (hosting) · Git y GitHub

---

## Requisitos del sistema

Para ejecutar la aplicación localmente se necesitan los siguientes programas instalados:

| Herramienta | Versión mínima | Para qué se usa | Enlace de descarga |
|---|---|---|---|
| **Docker Desktop** | 24.0 (incluye Compose v2) | Contenerizar y orquestar los servicios | https://www.docker.com/products/docker-desktop |
| **Git** | 2.30 | Clonar el repositorio | https://git-scm.com |

> **No es necesario** instalar Python, Node.js ni ninguna otra dependencia — Docker se encarga de todo eso dentro de los contenedores.

**Recursos de hardware recomendados:**

| Recurso | Mínimo recomendado |
|---|---|
| RAM | 4 GB libres |
| Espacio en disco | 3 GB (imagen Docker + modelo) |
| CPU | 2 núcleos |

**Verificar que Docker esté instalado y corriendo:**

```bash
docker --version
# Docker version 24.x.x o superior

docker compose version
# Docker Compose version v2.x.x o superior

docker info
# Debe mostrar información del servidor (si muestra error, Docker Desktop no está corriendo)
```

---

## Estructura del repositorio

```text
.
├── README.md                # Este documento
├── requirements.txt         # Dependencias de Python para la API
├── Dockerfile               # Empaqueta la API (backend)
├── docker-compose.yml       # Orquesta API + frontend con un solo comando
├── .env.example             # Variables de entorno de ejemplo (sin credenciales reales)
├── .gitignore               # Archivos excluidos del repositorio
│
├── app/                     # API web (FastAPI)
│   ├── api.py               #   Endpoints: /health, /meta, /predict, /predict/batch, /history
│   └── schemas.py           #   Modelos de datos (Pydantic) para request/response
│
├── src/                     # Lógica de negocio reutilizable
│   ├── config.py            #   Rutas de archivos y constantes del proyecto
│   ├── features.py          #   Derivación de variables contextuales (tienda, feriados, petróleo)
│   └── predict.py           #   Carga del modelo y funciones de inferencia
│
├── data/
│   ├── reference/           # Tablas de apoyo incluidas en el repo (tiendas, feriados, petróleo)
│   │   ├── dim_stores.parquet
│   │   ├── oil_calendar.parquet
│   │   └── holidays_resolved.parquet
│   ├── processed/           # Datos de entrenamiento procesados (train.parquet)
│   └── raw/                 # Datos originales de Kaggle (NO incluidos — ver sección de datos)
│
├── models/
│   └── model_final.joblib   # Modelo LightGBM ya entrenado (incluido en el repo)
│
├── frontend/                # Interfaz web (React + Vite)
│   ├── src/                 #   Pantallas y componentes
│   ├── Dockerfile           #   Empaqueta el frontend (build + nginx)
│   ├── nginx.conf.template  #   Configuración del servidor web
│   └── .env.example         #   Variables de entorno del frontend
│
├── notebooks/               # Jupyter Notebooks del proceso de Big Data + ML
├── scripts/                 # Utilidades de preparación de datos
├── tests/                   # Pruebas automatizadas de la API
├── design/                  # Investigación UX/UI
├── lake/                    # Data lake por capas (Bronze/Silver/Gold)
└── docs/                    # Informes y documentación del proyecto
```

---

## Preparación de variables de entorno

El proyecto usa variables de entorno para configurar **puertos y direcciones**.
No hay contraseñas ni claves secretas que configurar — el modelo y los datos
viajan dentro del repositorio.

### Paso 1 — Copiar el archivo de ejemplo

```bash
# En Linux/macOS:
cp .env.example .env

# En Windows (PowerShell):
Copy-Item .env.example .env
```

### Paso 2 — Revisar el contenido

El archivo `.env.example` (y el `.env` creado a partir de él) contiene:

```dotenv
# Puerto en el host para la API (FastAPI/uvicorn)
BACKEND_PORT=8000

# Puerto en el host para el frontend (servido por nginx)
FRONTEND_PORT=3000

# URL que el navegador usa para llegar al backend.
# Debe apuntar al MISMO puerto que BACKEND_PORT.
VITE_API_BASE_URL=http://localhost:8000
```

### Paso 3 — Ajustar solo si es necesario

Los valores por defecto ya funcionan sin cambios. Solo modifica si:

- El **puerto 8000** ya está en uso en tu máquina → cambia `BACKEND_PORT` y `VITE_API_BASE_URL` al mismo valor alternativo (ej. `8080`).
- El **puerto 3000** ya está en uso → cambia `FRONTEND_PORT` (ej. `3001`).

> ⚠️ **Importante:** `BACKEND_PORT` y la URL en `VITE_API_BASE_URL` **siempre deben tener el mismo número de puerto**. Si cambias uno, cambia el otro.

### Variables del frontend (uso sin Docker)

Si vas a correr el frontend manualmente (sin Docker), también copia el `.env.example` del frontend:

```bash
# En Linux/macOS:
cp frontend/.env.example frontend/.env

# En Windows (PowerShell):
Copy-Item frontend\.env.example frontend\.env
```

---

## Comandos de construcción

### Opción A — Construir y levantar todo con un solo comando (recomendado)

Este es el flujo normal. Docker Compose construye las imágenes automáticamente si no existen:

```bash
docker compose up --build
```

Esto hace secuencialmente:
1. Construye la imagen del **backend** (descarga Python 3.13-slim, instala dependencias)
2. Construye la imagen del **frontend** (descarga Node, compila React, configura nginx)
3. Levanta ambos contenedores
4. Espera a que el backend pase su healthcheck antes de levantar el frontend

### Opción B — Construir las imágenes por separado (sin levantar)

Útil para inspeccionar o subir imágenes a un registro:

```bash
# Solo construir el backend:
docker build -t prediventa-backend:latest .

# Solo construir el frontend:
docker build -t prediventa-frontend:latest ./frontend \
  --build-arg VITE_API_BASE_URL=http://localhost:8000
```

### Opción C — Forzar reconstrucción desde cero (sin caché)

Usar cuando los cambios no se reflejan después de un build:

```bash
docker compose build --no-cache
docker compose up
```

---

## Inicio y detención de los servicios

### Tabla de comandos principales

| Acción | Comando |
|---|---|
| **Levantar (con construcción)** | `docker compose up --build` |
| **Levantar (sin reconstruir)** | `docker compose up` |
| **Levantar en segundo plano** | `docker compose up -d` |
| **Ver logs en tiempo real** | `docker compose logs -f` |
| **Ver logs solo del backend** | `docker compose logs -f backend` |
| **Ver logs solo del frontend** | `docker compose logs -f frontend` |
| **Ver contenedores activos** | `docker compose ps` |
| **Ver todos los contenedores** | `docker ps -a` |
| **Detener (conservar imágenes)** | `docker compose stop` |
| **Detener y eliminar contenedores** | `docker compose down` |
| **Detener, eliminar y limpiar imágenes** | `docker compose down --rmi all` |
| **Reiniciar un servicio** | `docker compose restart backend` |

### Acceso a los servicios después de levantar

Una vez que `docker compose up` muestre `✔ Container ... Started`, accede a:

| Servicio | URL local |
|---|---|
| **Interfaz web (frontend)** | http://localhost:3000 |
| **API — Documentación interactiva (Swagger)** | http://localhost:8000/docs |
| **API — Estado de salud** | http://localhost:8000/health |
| **API — Documentación alternativa (ReDoc)** | http://localhost:8000/redoc |

> El frontend espera automáticamente a que el backend esté listo (healthcheck de 15 s). Si abres `http://localhost:3000` y ves que carga lento la primera vez, es normal.

---

## Almacenamiento de datos (en lugar de base de datos)

Este proyecto **no usa una base de datos relacional** (PostgreSQL, MySQL, etc.).
En su lugar, los datos de referencia se almacenan como **archivos Parquet** ya
incluidos en el repositorio:

| Archivo | Ubicación | Contenido |
|---|---|---|
| `dim_stores.parquet` | `data/reference/` | Información de cada tienda (ciudad, estado, tipo, cluster) |
| `oil_calendar.parquet` | `data/reference/` | Precio histórico del petróleo WTI por fecha |
| `holidays_resolved.parquet` | `data/reference/` | Feriados y eventos especiales nacionales, regionales y locales |
| `train.parquet` | `data/processed/` | Datos históricos de ventas del conjunto de entrenamiento |
| `model_final.joblib` | `models/` | Modelo LightGBM serializado, listo para inferencia |

**¿Por qué Parquet en lugar de una base de datos?**

Los datos de referencia son **estáticos** (no cambian en tiempo de ejecución).
Al incluirlos directamente en el repositorio como archivos Parquet:

- No hay paso de "inicialización de base de datos" — la API los lee al arrancar.
- El despliegue es más simple: no se necesita un contenedor extra ni un servidor de BD.
- Parquet es el formato nativo del ecosistema Big Data (Spark, pandas, PyArrow) con el que se trabajó durante el proyecto.

> **El endpoint `/health`** verifica que estos tres archivos Parquet estén presentes y el modelo esté cargado. Si muestra `"status": "ok"`, todo está bien.

---

## Ejemplos de solicitudes a la API

La API expone su documentación interactiva en `http://localhost:8000/docs` (Swagger UI).
También se puede consumir directamente con `curl` o cualquier cliente HTTP.

---

### 1. Verificar estado del servicio — `GET /health`

```bash
curl -s http://localhost:8000/health | python -m json.tool
```

**Respuesta esperada (servicio OK):**

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_version": "1.0.0",
  "algorithm": "LightGBM (LGBMRegressor)",
  "trained_at": "2025-06-01",
  "n_features": 17,
  "reference_tables": {
    "dim_stores": true,
    "oil_calendar": true,
    "holidays_resolved": true
  }
}
```

---

### 2. Obtener valores válidos para el formulario — `GET /meta`

Devuelve la lista de tiendas, familias de producto y rango de fechas válidas.

```bash
curl -s http://localhost:8000/meta | python -m json.tool
```

**Respuesta esperada (extracto):**

```json
{
  "trained_stores": [
    {"store_nbr": 1, "city": "Quito", "state": "Pichincha", "type": "D", "cluster": 13},
    {"store_nbr": 2, "city": "Quito", "state": "Pichincha", "type": "D", "cluster": 13}
  ],
  "trained_families": ["AUTOMOTIVE", "BABY CARE", "BEAUTY", "BEVERAGES", "BOOKS", "GROCERY I"],
  "date_min": "2017-08-16",
  "date_max": "2018-08-15"
}
```

---

### 3. Predicción individual — `POST /predict`

Predice las ventas de una familia de producto en una tienda para una fecha específica.

**Parámetros de entrada:**
- `date` — Fecha a predecir (formato `YYYY-MM-DD`). Debe ser posterior a `2017-08-15`.
- `store_nbr` — Número de tienda (una de las 20 tiendas entrenadas).
- `family` — Familia de producto (una de las 33 familias válidas).
- `onpromotion` — Número de ítems en promoción ese día.

```bash
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2017-08-16",
    "store_nbr": 44,
    "family": "GROCERY I",
    "onpromotion": 12
  }' | python -m json.tool
```

**Respuesta esperada:**

```json
{
  "prediction": 3241.87,
  "model_version": "1.0.0",
  "features_used": {
    "city": "Quito",
    "state": "Pichincha",
    "store_type": "A",
    "cluster": 5,
    "dcoilwtico": 47.57,
    "is_holiday": 0,
    "is_event": 0,
    "year": 2017,
    "month": 8,
    "day_of_week": 2,
    "day_of_year": 228,
    "week_of_month": 3,
    "quarter": 3,
    "is_weekend": 0
  },
  "explanation": {
    "summary": "Se esperan aproximadamente 3,242 unidades vendidas.",
    "comparison_to_average": "Por encima del promedio histórico de esta tienda y familia."
  }
}
```

---

### 4. Predicción en lote — `POST /predict/batch`

Predice para múltiples combinaciones de tienda/familia/fecha en una sola solicitud (máximo 10 ítems).

```bash
curl -s -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {"date": "2017-09-01", "store_nbr": 1, "family": "BEVERAGES", "onpromotion": 5},
      {"date": "2017-09-01", "store_nbr": 2, "family": "BEVERAGES", "onpromotion": 5},
      {"date": "2017-09-01", "store_nbr": 3, "family": "BEVERAGES", "onpromotion": 5}
    ]
  }' | python -m json.tool
```

**Respuesta esperada:**

```json
[
  {"prediction": 1482.3, "model_version": "1.0.0", "features_used": {...}, "explanation": {...}},
  {"prediction": 1250.9, "model_version": "1.0.0", "features_used": {...}, "explanation": {...}},
  {"prediction": 983.4,  "model_version": "1.0.0", "features_used": {...}, "explanation": {...}}
]
```

---

### 5. Historial real de ventas — `GET /history`

Obtiene el promedio histórico real de ventas de una tienda y familia para comparar contra la predicción.

```bash
curl -s "http://localhost:8000/history?store_nbr=44&family=GROCERY%20I" \
  | python -m json.tool
```

**Respuesta esperada:**

```json
{
  "store_nbr": 44,
  "family": "GROCERY I",
  "mean_sales": 2987.42,
  "median_sales": 2850.0,
  "by_day_of_week": {
    "0": 3100.5,
    "1": 2900.3,
    "5": 3400.1,
    "6": 3250.8
  }
}
```

---

### Tabla resumen de endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/health` | Estado del servicio y del modelo |
| `GET` | `/meta` | Tiendas, familias y fechas válidas |
| `POST` | `/predict` | Predicción individual de ventas |
| `POST` | `/predict/batch` | Predicción en lote (máx. 10 ítems) |
| `GET` | `/history` | Historial real de ventas por tienda y familia |
| `GET` | `/docs` | Documentación interactiva (Swagger UI) |
| `GET` | `/redoc` | Documentación alternativa (ReDoc) |

---

## Manual de uso de la interfaz

La aplicación tiene 4 pantallas:

- **Inicio** — Resumen del proyecto y métricas de precisión del modelo (R² = 0.9568).

- **Predicción** — Pantalla principal. Se elige tienda, familia de producto, fecha y si habrá promoción; la app devuelve cuántas unidades se espera vender ese día comparado con el promedio histórico real.

- **Comparación** — Para decidir *dónde* despachar primero. Se elige una familia y fecha, se marcan varias tiendas (hasta 10), y la app las ordena de mayor a menor demanda esperada.

- **Contexto** — Historial real de ventas de una tienda y familia para entender el patrón antes de confiar en una predicción puntual.

---

## Errores frecuentes y soluciones

### Error 1 — El frontend no arranca o muestra "504 Gateway Timeout"

**Síntoma:** Al abrir `http://localhost:3000` el navegador muestra un error de conexión o `502/504`.

**Causa:** El contenedor `frontend` arranca **después** de que el `backend` pase su healthcheck (15 segundos). Si el backend tarda en cargar el modelo, el frontend queda esperando. También puede ocurrir si el backend falló al iniciar.

**Diagnóstico:**
```bash
# Ver el estado de ambos contenedores:
docker compose ps

# Ver logs del backend para identificar el error:
docker compose logs backend
```

**Solución:**
```bash
# Esperar ~30 segundos y volver a intentar.
# Si el backend sigue en estado "starting", verificar sus logs.
# Si hay un error de modelo o archivo faltante, ver Error 3.

# Reiniciar solo el backend:
docker compose restart backend

# Esperar a que pase el healthcheck y luego levantar el frontend:
docker compose up frontend
```

---

### Error 2 — Puerto ya en uso (`address already in use` / `Bind for 0.0.0.0:8000 failed`)

**Síntoma:** Al ejecutar `docker compose up`, aparece un error similar a:

```
Error response from daemon: Ports are not available:
  exposing port TCP 0.0.0.0:8000 -> 127.0.0.1:0: listen tcp4 0.0.0.0:8000: bind: address already in use
```

**Causa:** Otro proceso en la máquina ya está usando el puerto 8000 (backend) o el 3000 (frontend).

**Diagnóstico:**
```bash
# En Linux/macOS — ver qué proceso usa el puerto 8000:
lsof -i :8000

# En Windows (PowerShell):
netstat -ano | findstr :8000
```

**Solución — Opción A:** Cambiar el puerto en el `.env`:
```dotenv
BACKEND_PORT=8080
VITE_API_BASE_URL=http://localhost:8080
FRONTEND_PORT=3001
```
Luego volver a levantar:
```bash
docker compose down
docker compose up --build
```

**Solución — Opción B:** Detener el proceso que ocupa el puerto:
```bash
# En Linux/macOS (reemplazar PID con el número encontrado):
kill -9 <PID>

# En Windows (reemplazar PID con el número encontrado):
taskkill /PID <PID> /F
```

---

### Error 3 — La API responde `"status": "degraded"` o `"model_loaded": false`

**Síntoma:** El endpoint `GET /health` devuelve:

```json
{
  "status": "degraded",
  "model_loaded": false,
  "reference_tables": {
    "dim_stores": false,
    "oil_calendar": true,
    "holidays_resolved": true
  }
}
```

O al hacer `POST /predict` se recibe:
```json
{"detail": "El modelo no está disponible."}
```

**Causa más frecuente A — Archivos faltantes en el repositorio:** Ocurre si el repositorio fue clonado con una versión anterior que no incluía el modelo o las tablas Parquet, o si el `git clone` fue incompleto.

**Solución:**
```bash
# Verificar que los archivos existan:
ls models/model_final.joblib
ls data/reference/dim_stores.parquet
ls data/reference/oil_calendar.parquet
ls data/reference/holidays_resolved.parquet

# Si falta alguno, actualizar el repositorio:
git pull origin main

# Reconstruir la imagen con los archivos actualizados:
docker compose down
docker compose up --build
```

**Causa B — Clonado superficial (`--depth 1`):** Un `git clone --depth 1` puede omitir archivos grandes rastreados por Git LFS u omitir carpetas en repos con submódulos.

**Solución:**
```bash
# Clonar sin profundidad limitada:
git clone https://github.com/<usuario>/<repositorio>.git
```

**Causa C — Error en la imagen de Docker:** La imagen fue construida antes de agregar el modelo al repositorio.

**Solución:**
```bash
# Forzar reconstrucción desde cero:
docker compose down
docker compose build --no-cache
docker compose up
```

---

## Instalación manual (sin Docker)

Útil si quieres modificar el código y ver los cambios al instante.
Requiere **Python 3.13** y **Node.js 20** instalados localmente.

**La API:**
```bash
pip install -r requirements.txt
uvicorn app.api:app --reload --port 8000
```

**La interfaz** (en otra terminal, con la API ya corriendo):
```bash
cd frontend
npm ci
npm run dev
```

La app queda disponible en `http://localhost:5173`.

Build de producción de la interfaz:
```bash
npm run build
```

---

## Cómo reproducir el entrenamiento del modelo

**Esto es opcional.** La aplicación ya usa un modelo entrenado
(`models/model_final.joblib`). Estos pasos son solo para quien quiera
reproducir el proceso completo desde los datos crudos de Kaggle.

Requiere descargar el dataset de Kaggle primero (ver [¿Con qué datos trabaja?](#con-qué-datos-trabaja)) y tener PySpark disponible. Los notebooks de `notebooks/` se corren en este orden:

1. **`Pipeline_ETL_FaseII_CorporacionFavorita.ipynb`** — Limpieza y organización de datos por capas (arquitectura Medallion: Bronze → Silver → Gold).
2. **`EdaPredictivo.ipynb`** — Análisis exploratorio con 6 consultas en Spark SQL para validar patrones del negocio.
3. **`ModeloSpark.ipynb`** — Entrenamiento distribuido con Spark MLlib sobre los 3+ millones de registros.
4. **`Preprocesamiento_y_muestreo.ipynb`** — Preparación de datos para Machine Learning (muestra representativa, conjuntos train/val).
5. **`Comparativa_de_modelos_Serializacion_modelo.ipynb`** — Comparativa de modelos, selección del mejor (LightGBM) y serialización a `models/model_final.joblib`.

> **¿Por qué hay dos modelos (Spark y LightGBM)?** El modelo de Spark demuestra que el entrenamiento funciona de forma distribuida sobre todo el volumen de datos (evidencia de Big Data). El modelo LightGBM es el que usa la aplicación, por ser liviano y responder al instante sin necesitar un clúster Spark corriendo en producción.

---

## Estado del proyecto

Sprint 5 (Despliegue y Cierre) completo: el modelo está entrenado, la
aplicación (API + interfaz) está empaquetada con Docker y publicada en
producción — ver [Accede a la aplicación](#accede-a-la-aplicación).

**Métricas del modelo final (LightGBM):**
- RMSE: 293.36
- MAE: 88.06
- R²: 0.9568
