# Jobs-To-Be-Done (JTBD)

**Paquete de trabajo:** WP-04 (Sprint 0 — UX Descubrir)
**Fecha:** 24/07/2026

Un JTBD describe el *progreso* que la persona quiere lograr, no la funcionalidad. Formato canónico:
**Cuando** [situación], **quiero** [motivación], **para** [resultado esperado].

Cada JTBD incluye además sus *fuerzas* (qué empuja hacia usar la herramienta y qué frena), porque eso orienta directamente el diseño.

---

## JTBD-1 — Gerente de Sucursal (Rosa)

> **Cuando** estoy planificando el pedido de reabastecimiento de mañana y no sé si será un día fuerte o flojo,
> **quiero** una estimación confiable de cuánto se venderá de cada familia en *mi* tienda,
> **para** pedir la cantidad justa y evitar tanto la percha vacía como el producto que se me caduca en bodega.

**Fuerzas a favor (pull):** el miedo a que la reviva su jefe regional por un quiebre de stock; el bono trimestral atado a mermas.
**Fuerzas en contra (push-back):** desconfianza en "otro sistema más"; no tiene tiempo ni paciencia para interfaces complicadas a las 7am.
**Criterio de contratación:** que le dé un número claro en menos de 3 clics y que ese número le haya acertado antes.

---

## JTBD-2 — Analista de Logística (Diego)

> **Cuando** estoy planificando los despachos del centro de distribución hacia las sucursales de una ruta,
> **quiero** comparar la demanda esperada de varias tiendas cercanas de un vistazo,
> **para** redistribuir el stock de forma anticipada y consolidar rutas, evitando despachos de emergencia caros.

**Fuerzas a favor (pull):** el costo y el estrés de los despachos urgentes; la presión de optimizar camiones.
**Fuerzas en contra (push-back):** no confía en un número que no pueda explicar; si no ve *por qué* el modelo predice eso, no lo usa.
**Criterio de contratación:** una vista comparada, filtrable y exportable, con el contexto (feriado, promoción) que explica cada predicción.

---

## JTBD-3 — Jefe de Compras (Marta)

> **Cuando** estoy por comprometer un volumen de compra con un proveedor para las próximas semanas,
> **quiero** proyectar la demanda agregada por familia y región, incluyendo el efecto de activar promociones,
> **para** negociar el volumen y el precio correctos sin sobre-comprar producto que luego no rote.

**Fuerzas a favor (pull):** los descuentos por volumen que puede capturar; el costo de quedarse con inventario estancado en bodega central.
**Fuerzas en contra (push-back):** ya tiene sus propios reportes; la herramienta debe darle algo que Excel no le da (el efecto de la promoción y del contexto macro).
**Criterio de contratación:** proyección agregada, capacidad de simular `onpromotion`, y una tendencia mensual creíble.

---

## Síntesis: el "job" común

Los tres comparten un mismo trabajo de fondo:

> **Pasar de decidir por corazonada o por promedio histórico, a decidir con una estimación defendible de la demanda futura.**

Lo que cambia entre ellos es el **grano** (una tienda / varias tiendas / familia-región) y el **horizonte** (día / días / semanas). El diseño debe servir el mismo job en tres resoluciones distintas — esa es la tesis de las tres pantallas del prototipo (WP-31).
