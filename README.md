# Predicción de Ventas Minoristas con Big Data y Machine Learning

Un proyecto que anticipa cuánto se venderá en cada tienda para ayudar a decidir
mejor las compras, el inventario y el reabastecimiento.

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

En resumen: pasar de decidir "por instinto" o por el promedio del año pasado, a
decidir con una estimación confiable y explicable.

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
> y por las políticas de Kaggle. Para reproducir el proyecto, deben descargarse
> desde el enlace oficial.

---

## ¿Cómo está construido?

El proyecto combina tres disciplinas que trabajan juntas:

- **Big Data** — procesa los millones de registros de forma ordenada y por capas,
  limpiando y preparando la información paso a paso hasta dejarla lista para
  analizar.
- **Machine Learning** — entrena y compara varios modelos de predicción, y
  selecciona el que mejor anticipa la demanda.
- **UX/UI** — diseña, desde la investigación con usuarios, cómo debería ser la
  aplicación para que sea realmente útil a quien la usa.

Todo se apoya en la metodología **KDD** (descubrimiento de conocimiento en bases
de datos), un proceso ordenado que va desde entender el problema hasta desplegar
una solución funcional.

---

## Tecnologías principales

Python · Apache Spark (PySpark) · Spark SQL · scikit-learn · LightGBM ·
FastAPI · Jupyter Notebook · Git y GitHub

---

## Organización del repositorio

```text
.
├── README.md               # Este documento
├── requirements.txt        # Librerías necesarias
├── notebooks/              # El desarrollo paso a paso, en cuadernos ejecutables
├── src/                    # Código reutilizable del proyecto
├── app/                    # Servicio que entrega las predicciones
├── data/
│   ├── raw/                # Datos originales de Kaggle (no incluidos)
│   ├── reference/          # Tablas de apoyo (tiendas, feriados, petróleo)
│   └── processed/          # Datos ya limpios y listos para entrenar
├── models/                 # El modelo final y su documentación
├── design/                 # Investigación y diseño de la aplicación (UX/UI)
└── docs/                   # Informes y documentación del proyecto
```

---

## Objetivo general

Diseñar una solución basada en Big Data y Machine Learning que analice el
historial de ventas de la Corporación Favorita y permita anticipar la demanda
diaria de productos en sus distintas sucursales, apoyando decisiones más
acertadas de compra, inventario y reabastecimiento.

---

## Estado del proyecto

En desarrollo. Las etapas de análisis, preparación de datos y modelado están
completas; actualmente se trabaja en la aplicación que pondrá las predicciones a
disposición del usuario final.

---

## Cómo levantar la API

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

2. Arrancar el servidor en modo desarrollo:
   ```bash
   uvicorn app.api:app --reload --port 8000
   ```
   La documentación de la API estará disponible en `http://127.0.0.1:8000/docs`.

---

## Cómo levantar el frontend (desarrollo)

El frontend (`frontend/`) es una SPA en React + Vite que consume la API anterior.
Requiere que la API esté corriendo en paralelo (por defecto en `http://127.0.0.1:8000`,
configurable vía `frontend/.env.development`, variable `VITE_API_BASE_URL`).

1. Instalar dependencias (usa `npm ci` para una instalación reproducible a partir de `package-lock.json`):
   ```bash
   cd frontend
   npm ci
   ```

2. Con la API ya corriendo (paso anterior), arrancar el servidor de desarrollo:
   ```bash
   npm run dev
   ```
   La app estará disponible en `http://localhost:5173`.

3. Build de producción:
   ```bash
   npm run build
   ```

---

## Cómo ejecutar con Docker (WP-50)

Requiere Docker y Docker Compose V2 (`docker compose`). No hace falta instalar
Python ni Node en el host — el backend (FastAPI) y el frontend (React + Vite,
servido con nginx) se construyen y levantan juntos con un único comando.

1. (Opcional) copiar las variables de entorno de ejemplo:
   ```bash
   cp .env.example .env
   ```
   Los valores por defecto ya funcionan sin cambios (`BACKEND_PORT=8000`,
   `FRONTEND_PORT=3000`).

2. Levantar ambos servicios:
   ```bash
   docker compose up --build
   ```

3. Acceder a la aplicación:
   - Frontend: `http://localhost:3000`
   - API (docs Swagger): `http://localhost:8000/docs`
   - Estado del backend: `http://localhost:8000/health`

Los datos de referencia y el modelo entrenado (`models/model_final.joblib`) ya
están incluidos en el repositorio, por lo que la API queda operativa (`model_loaded: true`)
sin pasos adicionales.

Para detener y liberar los contenedores:
```bash
docker compose down
```