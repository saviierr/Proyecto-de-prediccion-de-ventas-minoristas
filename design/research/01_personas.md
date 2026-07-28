# Personas de Usuario — Predicción de Ventas Corporación Favorita

**Paquete de trabajo:** WP-04 (Sprint 0 — UX Descubrir)
**Metodología:** Doble Diamante, fase *Descubrir*
**Fecha:** 24/07/2026
**Autores:** Marlon Torres · Anderson Calva

> Estas personas se construyeron a partir de las 5 entrevistas proxy documentadas en `02_entrevistas_proxy.md` y del contexto de negocio definido en la Fase I del proyecto. Son arquetipos, no individuos reales; sintetizan patrones observados en los tres roles que consumen la predicción de ventas.

---

## Persona 1 — Rosa Alvarado · Gerente de Sucursal

![perfil](proxy) *Mujer, 41 años, Quito. 12 años en retail, 4 como gerente de una tienda tipo D, cluster 13.*

**Rol y contexto**
Dirige una sucursal de ~40 empleados. Responde por las ventas del local y por que las perchas no estén ni vacías ni saturadas. Empieza el día revisando qué faltó vender ayer por falta de stock. Su bono trimestral depende de cumplir la meta de ventas sin exceder el presupuesto de mermas.

**Nivel técnico:** bajo–medio. Usa el ERP corporativo y Excel. No sabe qué es un modelo de regresión ni le interesa; quiere un número en el que pueda confiar.

**🎯 Objetivo**
Mantener disponibilidad de producto en percha para no perder ventas, sin acumular inventario que caduque o inmovilice capital. En una frase suya: *"que el cliente nunca encuentre el espacio vacío, pero que a mí no se me pudra la fruta en la bodega."*

**😖 Frustración actual**
Hoy pide reabastecimiento "a ojo", comparando con la misma semana del año pasado en una hoja de Excel. Los feriados y las quincenas la descuadran: pide de más y le queda producto, o pide de menos y a media mañana ya no hay grocery en percha. Nadie le avisa con anticipación qué días van a ser fuertes. Cuando pide explicación al área central, le llega un promedio histórico que no distingue entre un martes normal y el 2 de noviembre.

**🧭 Decisión que toma con la predicción**
Ajustar el **pedido diario de reabastecimiento por familia de producto** para su tienda. Si la predicción para mañana en GROCERY I es un 30% más alta que el promedio, adelanta el pedido y coordina personal extra de reposición. Si es baja, frena el pedido para no acumular. La predicción convierte su "corazonada" en una cifra defendible ante su jefe regional.

**Cómo mide el éxito:** menos quiebres de stock reportados y menos merma al cierre de mes.

**Frase que debería poder decir usando la app:**
> "Mañana es quincena y hay feriado local: la app me dice que BEVERAGES sube fuerte, así que ya adelanté el pedido y puse dos reponedores extra en ese pasillo."

---

## Persona 2 — Diego Peñafiel · Analista de Logística

*Hombre, 29 años, Guayaquil. Ingeniero industrial, 3 años en el centro de distribución. Coordina despachos hacia varias sucursales.*

**Rol y contexto**
No mira una sola tienda: mira la red. Planifica cuánto sale del centro de acopio hacia cada sucursal y en qué ruta. Trabaja con horizontes de días, no de horas. Su dolor es el desbalance: una tienda pide de más mientras otra cercana se queda seca, y él termina haciendo despachos de emergencia caros.

**Nivel técnico:** medio–alto. Cómodo con dashboards, tablas dinámicas y filtros. Aprecia poder comparar y exportar. Desconfía de un número sin contexto: quiere ver por qué el modelo predice eso.

**🎯 Objetivo**
Distribuir el stock disponible entre sucursales de forma anticipada y equilibrada, minimizando despachos urgentes y transferencias entre tiendas. Optimizar rutas y camiones con base en demanda esperada, no en reacción.

**😖 Frustración actual**
Reacciona en vez de anticipar. Se entera de que una tienda se quedó sin producto cuando el gerente ya está llamando molesto. No tiene una vista comparada de "qué tiendas van a necesitar qué mañana"; arma esa vista a mano, tienda por tienda, y para cuando termina, el dato ya cambió. Los feriados regionales lo complican: un feriado en Guayas no afecta a Pichincha, pero su planilla no distingue eso.

**🧭 Decisión que toma con la predicción**
Decidir **la asignación y priorización de despachos entre varias sucursales**. Compara la demanda predicha de tiendas cercanas y redistribuye el stock disponible antes de que aparezca el quiebre. Si la app le muestra que tres tiendas del cluster 6 en Guayaquil suben en PRODUCE por un feriado local, consolida ese despacho en una sola ruta en lugar de tres viajes de emergencia.

**Cómo mide el éxito:** menos despachos de emergencia, menos transferencias inter-tienda, mejor uso de camiones.

**Frase que debería poder decir usando la app:**
> "Comparé las cinco tiendas de la ruta norte para el fin de semana: dos suben fuerte y tres se mantienen. Reasigné el camión y evité dos despachos urgentes."

---

## Persona 3 — Marta Cedeño · Jefe de Compras

*Mujer, 47 años, Quito (oficina central). Administradora, 15 años en la cadena. Negocia con proveedores y define volúmenes de compra corporativos.*

**Rol y contexto**
Está un nivel por encima de la tienda individual. Negocia contratos y volúmenes con proveedores para toda la corporación o por región/familia. Su horizonte es semanal y mensual. Un error suyo no cuesta una percha vacía: cuesta un contenedor entero mal calculado. Le importan los márgenes, los descuentos por volumen y no quedarse con compromisos de compra que luego no rotan.

**Nivel técnico:** medio. Vive en reportes agregados y proyecciones. No quiere el detalle de una tienda; quiere la tendencia por familia y por región, y el impacto de las promociones.

**🎯 Objetivo**
Comprometer volúmenes de compra a proveedores que coincidan con la demanda real esperada, aprovechando descuentos por volumen sin sobre-comprar producto que se estanque o caduque en bodega central.

**😖 Frustración actual**
Negocia contra promedios históricos que no capturan el efecto de las promociones ni la estacionalidad fina. Cuando lanza una campaña de `onpromotion`, no tiene una estimación confiable de cuánto se disparará la demanda, así que compra conservador (y pierde venta) o agresivo (y le queda inventario). El precio del petróleo afecta el consumo en una economía dolarizada, pero ella no tiene forma de incorporar eso a su cálculo.

**🧭 Decisión que toma con la predicción**
Definir **el volumen de compra agregado a proveedores por familia y por región**, y decidir en qué familias vale la pena empujar una promoción. Usa la demanda predicha agregada (no por tienda) como base de negociación. Si la predicción muestra que BEVERAGES en la costa sube sostenidamente el próximo mes, compromete mayor volumen y negocia mejor precio. Simula el efecto de activar `onpromotion` sobre la demanda esperada antes de comprometerse.

**Cómo mide el éxito:** margen por familia, rotación del inventario comprado, menor sobre-stock en bodega central.

**Frase que debería poder decir usando la app:**
> "La app proyecta que GROCERY I en la sierra sube el próximo mes; comprometí más volumen con el proveedor y negocié un mejor precio por escala."

---

## Contraste rápido de los tres perfiles

| Dimensión | Rosa (Gerente) | Diego (Logística) | Marta (Compras) |
|---|---|---|---|
| **Unidad de análisis** | Una tienda | Varias tiendas (red) | Familia / región agregada |
| **Horizonte** | Diario | Días | Semanal / mensual |
| **Nivel técnico** | Bajo–medio | Medio–alto | Medio |
| **Decisión clave** | Pedido de reabastecimiento diario | Asignación de despachos | Volumen de compra a proveedor |
| **Lo que más valora** | Un número confiable y simple | Comparar y ver el porqué | Tendencia agregada y efecto de promociones |
| **Pantalla que más usa** | Predicción individual | Comparación multi-tienda | Contexto / tendencia agregada |

**Implicación de diseño (entrada para WP-13 y WP-31):** los tres roles justifican las tres pantallas del prototipo. Rosa vive en la pantalla de *Predicción*; Diego en la de *Comparación*; Marta en la de *Contexto/tendencia*. Un diseño que solo resuelva la predicción individual deja fuera a dos de los tres usuarios.
