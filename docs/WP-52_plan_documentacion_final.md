# WP-52 · Plan de Documentación Final

**Sprint:** 5 — Despliegue y Cierre
**Depende de:** WP-50 (Docker) y WP-51 (Despliegue en Render), ambos ya
funcionando en producción.
**Estado:** Plan — pendiente de ejecución

---

## 1. Objetivo

Dejar un `README.md` que le alcance a cualquier persona — un profesor
evaluando el proyecto, un compañero, alguien externo — para entender qué
hace la aplicación, instalarla y usarla **sin tener que preguntarnos nada ni
adivinar nada**, y sin necesitar conocimientos técnicos profundos para
entender de qué se trata.

**Regla para todo el contenido nuevo (README y el commit final):** lenguaje
simple, directo, sin tecnicismos innecesarios. Cuando un término técnico sea
inevitable (Docker, API, Swagger), se explica en una frase corta la primera
vez que aparece, en vez de asumir que el lector ya lo sabe.

---

## 2. Diagnóstico: qué ya existe y qué falta

El `README.md` actual (200 líneas) ya cubre varias cosas bien, pero quedó
desactualizado a medida que avanzaron los Sprints 4 y 5. Comparando contra
los 11 entregables mínimos que pide WP-52:

| Entregable pedido | Estado actual |
|---|---|
| Descripción general del proyecto | ✅ Ya existe ("¿Qué problema resuelve?") |
| Tecnologías utilizadas | ⚠️ Existe, pero falta todo lo de Sprint 4-5: Docker, nginx, Render, React/Vite |
| Estructura del repositorio | ⚠️ Existe, pero el árbol no incluye `frontend/`, `tests/`, `scripts/`, `Dockerfile`, `docker-compose.yml` |
| Guía para ejecutar con Docker | ✅ Ya existe (agregada en WP-50) |
| Variables de entorno | ⚠️ Los archivos `.env.example` existen, pero el README no explica qué hace cada variable |
| Arquitectura de la solución | ❌ No existe — hoy solo hay una descripción de alto nivel ("Big Data / ML / UX-UI trabajan juntos"), no cómo se conectan el navegador, el frontend, el backend y el modelo |
| Requisitos de instalación | ⚠️ Disperso entre 3 secciones distintas, no hay un solo lugar que diga "esto es lo que necesitas tener instalado" |
| Manual de uso de la aplicación | ❌ No existe — no se explica qué hace cada pantalla (Inicio, Predicción, Comparación, Contexto) |
| Documentación de la API | ⚠️ Solo se menciona la URL de `/docs`, no se explica qué es ni cómo usarla |
| Evidencias / capturas | ❌ No hay ninguna imagen de la aplicación funcionando |
| Reproducir el entrenamiento del modelo | ❌ Los notebooks existen en `notebooks/` pero el README no dice en qué orden correrlos ni qué hace cada uno |

Además, "Estado del proyecto" (línea 122) todavía dice **"En desarrollo"**,
lo cual ya no es cierto — el proyecto está desplegado y funcionando en
Render (WP-51). Y las URLs públicas del frontend y la API, que ya existen,
todavía no están en el README.

---

## 3. Enfoque

Todo se resuelve **reescribiendo y ampliando el `README.md` existente**
(no se crean documentos nuevos y sueltos que alguien tendría que ir a
buscar aparte — la idea es que todo esté en un solo lugar, de principio a
fin). Se agrega un índice al inicio para que no se sienta como un muro de
texto.

Estructura final del README (en orden):

1. **Portada** (ya existe) + **índice** con enlaces internos (nuevo).
2. **Accede a la aplicación** (nuevo, arriba de todo y visible): las dos
   URLs públicas de Render — sin instalar nada, cualquiera puede abrir el
   link y probarla.
3. Información del proyecto, problema que resuelve, datos (ya existen, se
   mantienen).
4. **Arquitectura de la solución** (nuevo): un diagrama simple en texto
   (no hace falta una herramienta externa) mostrando el camino que sigue
   una predicción: *navegador → frontend (React) → API (FastAPI) → modelo
   entrenado (LightGBM) → respuesta*, y dónde entran los datos de apoyo
   (tiendas, feriados, petróleo). Explicado en una frase por cada pieza,
   sin asumir que el lector sabe qué es cada tecnología.
5. Tecnologías (se actualiza la lista existente, agregando lo de Docker,
   React/Vite, nginx y Render).
6. **Requisitos e instalación** (nuevo, unifica lo que hoy está repartido):
   dos caminos con la misma jerarquía visual —
   - "Quiero probarlo sin instalar nada" → las URLs públicas de nuevo.
   - "Quiero correrlo en mi máquina" → Docker (recomendado, un solo
     comando) o instalación manual (Python + Node), reusando el contenido
     que ya existe en las secciones de Docker/API/frontend actuales.
7. **Variables de entorno** (nuevo): una tabla con cada variable de
   `.env.example` (raíz y `frontend/`), qué controla y su valor por
   defecto — en vez de solo decir "existe un `.env.example`".
8. **Manual de uso** (nuevo): qué se puede hacer en cada una de las 4
   pantallas (Inicio, Predicción, Comparación, Contexto), en lenguaje de
   "qué gano yo al usar esto" (igual que ya está escrito el resto del
   README), no de botones y campos técnicos.
9. **Documentación de la API** (nuevo, corto): qué es Swagger/OpenAPI en
   una frase, el enlace a `/docs`, y un ejemplo mínimo de qué se le manda a
   `/predict` y qué devuelve.
10. **Estructura del repositorio** (se actualiza el árbol existente para
    reflejar el estado real del repo).
11. **Evidencias** (nuevo): capturas de pantalla reales de la aplicación
    funcionando (Inicio, una predicción con resultado, la comparación
    multi-tienda, y una vista en celular). Ver nota de la sección 5 sobre
    cómo se obtienen.
12. **Cómo reproducir el entrenamiento del modelo** (nuevo): los 5
    notebooks de `notebooks/` en el orden en que se deben correr, con una
    frase de qué hace cada uno, aclarando que **esto es opcional** — el
    modelo ya entrenado (`models/model_final.joblib`) es el que usa la
    aplicación, así que nadie necesita reentrenar nada para poder usarla.
13. Se actualiza "Estado del proyecto" a algo real y fechado ("Desplegado
    en producción, Sprint 5 completo") en vez de "En desarrollo".

---

## 4. Archivos a modificar/crear

| Archivo | Cambio |
|---|---|
| `README.md` | Reescritura y ampliación según la sección 3 |
| `docs/screenshots/*.png` | Nuevas — capturas reales de la app (ver nota abajo) |

No se toca código de la aplicación ni configuración — WP-52 es
exclusivamente documentación.

---

## 5. Nota sobre las capturas de pantalla

Ya verifiqué que en este entorno el panel de navegador que uso para probar
la app **no puede generar capturas de imagen** (falla al tomar screenshot
porque el panel no está siendo mostrado visualmente en esta sesión) — sí
puedo leer el contenido de la página, hacer clic, llenar formularios y
revisar la consola, pero no producir un archivo `.png`.

Dos opciones para resolverlo cuando se ejecute este plan:

- **Tú tomas 4 capturas** desde tu navegador (Inicio, una predicción con
  resultado, la comparación con la tabla, y la vista en celular con el
  diseño responsive de la sección anterior) y me las pasas para
  incorporarlas al README.
- Si en el momento de ejecutar el plan el panel de navegador sí compone
  imágenes (puede depender de cómo se abra la sesión), lo intento
  directamente y solo te pido las capturas si vuelve a fallar.

---

## 6. Verificación (Definition of Done)

- [ ] Seguir el `README.md` de punta a punta, paso por paso, tal como
      quedó escrito (no de memoria) y confirmar que efectivamente alcanza
      para instalar y correr el proyecto sin información adicional —
      cumple literalmente el primer punto del DoD de WP-52.
- [ ] Revisar que no quede ninguna afirmación desactualizada ("En
      desarrollo", URLs faltantes, árbol de carpetas viejo).
- [ ] Confirmar que los enlaces funcionan de verdad: las 2 URLs públicas de
      Render y `/docs` de la API.
- [ ] Los 11 entregables de la tabla de la sección 2 quedan todos en ✅.
- [ ] Pasar el README completo por una revisión de "¿esto lo entendería
      alguien que no sabe programar?" antes de darlo por cerrado.
