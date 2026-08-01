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
7. [Requisitos e instalación](#requisitos-e-instalación)
8. [Variables de entorno](#variables-de-entorno)
9. [Manual de uso](#manual-de-uso)
10. [Documentación de la API](#documentación-de-la-api)
11. [Estructura del repositorio](#estructura-del-repositorio)
12. [Evidencias](#evidencias)
13. [Cómo reproducir el entrenamiento del modelo](#cómo-reproducir-el-entrenamiento-del-modelo)
14. [Estado del proyecto](#estado-del-proyecto)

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
> y por las políticas de Kaggle. Para reproducir el proyecto desde cero (no para
> usar la aplicación, que ya trae su modelo listo), deben descargarse desde el
> enlace oficial.

---

## Arquitectura de la solución

En palabras simples, así viaja una predicción de punta a punta:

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
   Datos de apoyo    ──── tablas pequeñas con las tiendas, los feriados
   (tiendas, feriados,     y el precio del petróleo, para no pedirle esos
    petróleo)               datos a la persona que usa la app
          │
          ▼
   Respuesta con la venta estimada, de vuelta al navegador
```

Cosas importantes de este diseño:

- **La persona que usa la app solo llena 4 datos** (tienda, familia de
  producto, fecha y si hay promoción). El resto de la información que el
  modelo necesita (ciudad, clima económico, si es feriado, etc.) la calcula
  la API sola — así el formulario es simple aunque el modelo por dentro use
  17 variables.
- **El frontend y la API son dos piezas separadas** que se hablan por
  internet (HTTP). Esto permite desplegarlas, actualizarlas y escalarlas por
  separado.
- **El modelo ya viene entrenado** dentro del proyecto (`models/model_final.joblib`).
  La aplicación no entrena nada en vivo — solo usa ese modelo para calcular
  predicciones al instante. Entrenarlo desde cero es un proceso aparte (ver
  [Cómo reproducir el entrenamiento del modelo](#cómo-reproducir-el-entrenamiento-del-modelo)).
- **Todo corre dentro de contenedores Docker**, tanto en la máquina de
  cualquiera que lo instale como en el servidor donde está publicado
  (Render) — así funciona igual en todos lados, sin sorpresas de "en mi
  computadora sí funcionaba".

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

## Requisitos e instalación

### Opción 1 — Probarla sin instalar nada

Usa las URLs de la sección [Accede a la aplicación](#accede-a-la-aplicación).
No requiere ningún requisito.

### Opción 2 — Correrla en tu máquina con Docker (recomendado)

Es la forma más simple: un solo comando levanta tanto la API como la
interfaz, ya configuradas para hablar entre sí.

**Requisito:** tener [Docker](https://www.docker.com/) instalado (incluye
Docker Compose). No hace falta instalar Python ni Node en tu computadora —
Docker se encarga de todo eso dentro de los contenedores.

1. (Opcional) copiar las variables de entorno de ejemplo:
   ```bash
   cp .env.example .env
   ```
   Los valores por defecto ya funcionan sin cambios.

2. Levantar ambos servicios:
   ```bash
   docker compose up --build
   ```

3. Acceder a la aplicación:
   - Interfaz: `http://localhost:3000`
   - API (documentación interactiva): `http://localhost:8000/docs`
   - Estado de la API: `http://localhost:8000/health`

   El modelo y los datos de apoyo ya están incluidos en el repositorio, así
   que la API queda lista para predecir sin ningún paso adicional.

4. Para detener y liberar los contenedores:
   ```bash
   docker compose down
   ```

### Opción 3 — Instalación manual (sin Docker)

Útil si quieres modificar el código y ver los cambios al instante mientras
programas. Requiere **Python 3.13** y **Node.js 20** instalados.

**La API:**
```bash
pip install -r requirements.txt
uvicorn app.api:app --reload --port 8000
```
La documentación de la API queda disponible en `http://127.0.0.1:8000/docs`.

**La interfaz (`frontend/`)**, con la API del paso anterior ya corriendo:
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

## Variables de entorno

No hay contraseñas ni claves secretas que configurar — el modelo y los
datos de apoyo ya viajan dentro del repositorio. Las únicas variables
existentes controlan puertos y direcciones:

| Archivo | Variable | Para qué sirve | Valor por defecto |
|---|---|---|---|
| `.env.example` (raíz) | `BACKEND_PORT` | Puerto en tu máquina donde queda la API al usar Docker | `8000` |
| `.env.example` (raíz) | `FRONTEND_PORT` | Puerto en tu máquina donde queda la interfaz al usar Docker | `3000` |
| `.env.example` (raíz) | `VITE_API_BASE_URL` | Dirección que usa el navegador para llegar a la API. Debe apuntar al mismo puerto que `BACKEND_PORT` | `http://localhost:8000` |
| `frontend/.env.example` | `VITE_API_BASE_URL` | Lo mismo, pero para cuando corres la interfaz manualmente (Opción 3, sin Docker) | `http://127.0.0.1:8000` |

Copia el archivo `.env.example` correspondiente a `.env` y ajusta los
valores solo si necesitas usar puertos distintos a los que ya vienen por
defecto.

---

## Manual de uso

La aplicación tiene 4 pantallas, pensadas para las decisiones que realmente
toma alguien de una tienda o de logística:

- **Inicio** — resumen del proyecto y de qué tan confiable es el modelo
  (sus métricas de precisión), con accesos directos a las otras pantallas.

- **Predicción** — la pantalla principal. Se elige una tienda, una familia
  de producto, una fecha y si va a haber promoción, y la app devuelve
  cuántas unidades se espera vender ese día, comparado contra el promedio
  histórico real de esa tienda — para saber si es un día "normal" o
  atípico antes de decidir cuánto pedir.

- **Comparación** — para decidir *dónde* despachar primero. Se elige una
  familia de producto y una fecha, se marcan varias tiendas (hasta 10), y
  la app las ordena de mayor a menor demanda esperada — útil para priorizar
  qué sucursales abastecer primero cuando el stock es limitado.

- **Contexto** — el historial real de ventas de una tienda y familia
  específica, para entender el patrón antes de confiar en una predicción
  puntual.

Ver capturas de cada pantalla en la sección [Evidencias](#evidencias).

---

## Documentación de la API

La API expone su documentación de forma automática usando **Swagger UI**
(un estándar llamado OpenAPI): es una página donde se ve cada operación
disponible y se puede probar en vivo, sin escribir código, directamente
desde el navegador.

- En producción: https://proyecto-de-prediccion-de-ventas.onrender.com/docs
- En local (Docker u Opción 3): `http://localhost:8000/docs`

La operación principal es `POST /predict`. Por ejemplo, para pedir la venta
estimada de la familia "GROCERY I" en la tienda 44, el 16 de agosto de 2017,
con 12 unidades en promoción:

```jsonc
// Se envía:
{ "date": "2017-08-16", "store_nbr": 44, "family": "GROCERY I", "onpromotion": 12 }

// Se recibe:
{ "prediction": 3241.87, "model_version": "1.0.0",
  "features_used": { "city": "Quito", "cluster": 5, "dcoilwtico": 47.57, "is_holiday": 0 } }
```

Nótese que solo se piden 4 datos — el resto (`city`, `cluster`, precio del
petróleo, si es feriado, etc.) la API lo calcula sola, tal como se explica
en [Arquitectura de la solución](#arquitectura-de-la-solución).

---

## Estructura del repositorio

```text
.
├── README.md               # Este documento
├── requirements.txt        # Librerías de Python necesarias para la API y los notebooks
├── Dockerfile               # Empaqueta la API
├── docker-compose.yml       # Levanta API + interfaz juntas con un comando
├── .env.example              # Variables de entorno de ejemplo (raíz)
├── notebooks/               # El desarrollo paso a paso: limpieza de datos, análisis y entrenamiento del modelo
├── src/                     # Código reutilizable: configuración, cálculo de variables, predicción
├── app/                     # La API (FastAPI) que entrega las predicciones
├── scripts/                 # Utilidades puntuales de preparación de datos
├── tests/                   # Pruebas automatizadas de la API
├── data/
│   ├── raw/                 # Datos originales de Kaggle (no incluidos, ver "¿Con qué datos trabaja?")
│   ├── reference/            # Tablas de apoyo: tiendas, feriados, precio del petróleo
│   └── processed/            # Datos ya limpios y listos para entrenar
├── models/                  # El modelo final ya entrenado y su ficha técnica (model card)
├── frontend/                # La interfaz web (React + Vite)
│   ├── src/                 # Pantallas y componentes de la interfaz
│   ├── Dockerfile            # Empaqueta la interfaz (build + nginx)
│   └── nginx.conf.template   # Configuración del servidor que sirve la interfaz
├── design/                  # Investigación y diseño de la aplicación (UX/UI)
└── docs/                    # Informes, planes y documentación del proyecto
```

---

## Evidencias

*Capturas de la aplicación funcionando — Inicio, una predicción con
resultado, la comparación multi-tienda y la vista en celular.*

> Pendiente: esta sección se completa con capturas reales apenas estén
> disponibles.

---

## Cómo reproducir el entrenamiento del modelo

**Esto es opcional.** La aplicación ya usa un modelo entrenado
(`models/model_final.joblib`) — nadie necesita reentrenar nada para
instalar o usar la app (secciones anteriores). Estos pasos son solo para
quien quiera reproducir el proceso de Big Data + Machine Learning completo,
desde los datos crudos de Kaggle hasta un modelo nuevo.

Requiere descargar el dataset de Kaggle primero (ver
[¿Con qué datos trabaja?](#con-qué-datos-trabaja)) y tener PySpark
disponible. Los notebooks de `notebooks/` se corren en este orden:

1. **`Pipeline_ETL_FaseII_CorporacionFavorita.ipynb`** — toma los CSV
   originales de Kaggle y los limpia y organiza por capas (arquitectura
   Medallion: Bronze → Silver → Gold) hasta dejar una tabla lista para
   analizar y entrenar.
2. **`EdaPredictivo.ipynb`** — seis consultas analíticas en Spark SQL sobre
   los datos ya limpios (ranking de familias más vendidas, tendencia
   mensual, efecto de las promociones y los feriados, etc.), para validar
   los patrones del negocio antes de entrenar.
3. **`ModeloSpark.ipynb`** — entrena un modelo distribuido
   (`RandomForestRegressor` de Spark MLlib) sobre los datos completos, como
   evidencia de que el proceso escala a los más de 3 millones de registros.
   Este modelo no es el que usa la aplicación (ver más abajo por qué).
4. **`Preprocesamiento_y_muestreo.ipynb`** — prepara los datos para
   Machine Learning: selecciona una muestra representativa de tiendas y
   arma los conjuntos de entrenamiento y validación.
5. **`Comparativa_de_modelos_Serializacion_modelo.ipynb`** — entrena y
   compara varios modelos (regresión lineal, árboles, LightGBM, etc.),
   elige el que mejor predice, y lo guarda como
   `models/model_final.joblib` — **este es el modelo que efectivamente usa
   la aplicación**.

**¿Por qué hay dos modelos entrenados (Spark y LightGBM) y no es
redundante?** El modelo de Spark demuestra que el entrenamiento funciona
sobre todo el volumen de datos, de forma distribuida — es la evidencia de
Big Data. Pero ponerlo a servir predicciones en producción requeriría tener
un clúster de Spark corriendo todo el tiempo, algo poco práctico para una
aplicación web simple. Por eso la aplicación usa el modelo LightGBM, que es
liviano y responde al instante, entrenado sobre los mismos datos y las
mismas variables.

---

## Estado del proyecto

Sprint 5 (Despliegue y Cierre) completo: el modelo está entrenado, la
aplicación (API + interfaz) está empaquetada con Docker y publicada en
producción — ver [Accede a la aplicación](#accede-a-la-aplicación).
