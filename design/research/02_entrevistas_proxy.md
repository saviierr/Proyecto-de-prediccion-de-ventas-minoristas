# Entrevistas de Investigación (Proxy)

**Paquete de trabajo:** WP-04 (Sprint 0 — UX Descubrir)
**Fecha:** 22–23/07/2026
**Modalidad:** entrevistas semi-estructuradas, ~15 min cada una

> ⚠️ **NOTA METODOLÓGICA — ENTREVISTAS PROXY**
> No fue posible acceder a empleados reales de Corporación Favorita. Estas 5 entrevistas son **entrevistas proxy**: se realizaron a compañeros y personas del entorno académico que **actuaron el rol** (role-play) tras recibir una descripción del cargo y su contexto de negocio. Los hallazgos son verosímiles y útiles para orientar el diseño, pero **no sustituyen investigación con usuarios reales**. Toda persona construida a partir de estos datos hereda esta limitación y debe validarse con usuarios reales antes de decisiones de producto de alto impacto. Se documenta esta condición de forma transparente por honestidad metodológica.

## Guion base (común a las 5)

1. Cuéntame un día típico en tu rol. ¿Con qué empiezas?
2. Cuando tienes que decidir cuánto producto pedir/mover/comprar, ¿cómo lo haces hoy?
3. ¿Qué es lo que más se te complica de esa decisión?
4. ¿Qué pasa cuando te equivocas? ¿Quién lo nota?
5. Si tuvieras un número que te dijera cuánto se va a vender mañana/la próxima semana, ¿qué harías distinto?
6. ¿Confiarías en ese número? ¿Qué necesitarías para confiar?

---

## Entrevista P1 — Rol: Gerente de Sucursal
**Participante proxy:** compañero de clase (rol asignado). **Duración:** 14 min.

**Resumen de respuestas**
- *Día típico:* "Lo primero es ver qué se quedó sin vender ayer porque no había producto. Eso me duele, es venta que se fue."
- *Cómo decide hoy:* "Comparo con el año pasado en un Excel. Pero un martes normal no es igual a un martes de quincena, y el Excel no sabe eso."
- *Lo más difícil:* "Los feriados y las quincenas. Ahí siempre me descuadro, pido de más o de menos."
- *Cuando se equivoca:* "Si falta producto, el cliente se va y mi jefe regional me pregunta. Si sobra, se pudre y es merma que me cuentan al cierre."
- *Qué haría distinto:* "Si supiera desde hoy que mañana va a ser fuerte, adelanto el pedido y pongo gente extra reponiendo."
- *Confianza:* "Necesito que me haya acertado antes. Y que sea simple, no tengo tiempo de aprender un sistema raro a las siete de la mañana."

**Hallazgos clave**
- Trabaja a nivel de **una tienda** y horizonte **diario**.
- Dolor central: descuadre en feriados y quincenas.
- Requisito de UX: **simplicidad extrema** y **confianza construida con aciertos**.
→ Alimenta la persona **Rosa Alvarado**.

---

## Entrevista P2 — Rol: Gerente de Sucursal (segunda perspectiva)
**Participante proxy:** compañero de clase (rol asignado). **Duración:** 12 min.

**Resumen de respuestas**
- *Cómo decide hoy:* "A veces es puro instinto. Llevo años, ya me sé mi tienda, pero cuando cambia algo (una promo, un feriado local) el instinto falla."
- *Lo más difícil:* "Justificarle a mi jefe por qué pedí lo que pedí. 'Me pareció' no es una respuesta que le guste."
- *Qué haría distinto:* "Con un número podría decir 'pedí esto porque el sistema proyecta esta venta'. Eso me cubre."
- *Confianza:* "Que me muestre por qué. Si me dice 'sube porque es feriado y quincena', le creo más que a un número solo."

**Hallazgos clave**
- Aparece una necesidad nueva: la predicción como **respaldo defendible** ante el superior, no solo como cifra operativa.
- Incluso un usuario de bajo perfil técnico quiere una **mínima explicación** ("¿por qué sube?").
→ Refuerza a **Rosa** y aporta el requisito de mostrar los factores (feriado, quincena, promo) junto al número.

---

## Entrevista P3 — Rol: Analista de Logística
**Participante proxy:** compañero con perfil de ingeniería (rol asignado). **Duración:** 16 min.

**Resumen de respuestas**
- *Día típico:* "Coordino qué sale del centro de acopio y hacia dónde. No veo una tienda, veo la red completa."
- *Cómo decide hoy:* "Armo a mano una vista de qué va a necesitar cada tienda. Para cuando termino, el dato ya cambió."
- *Lo más difícil:* "El desbalance. Una tienda pide de más, la de al lado se queda seca, y yo termino mandando un camión de emergencia que cuesta un ojo."
- *Cuando se equivoca:* "Me entero tarde, cuando el gerente ya está llamando molesto porque se quedó sin producto."
- *Qué haría distinto:* "Si comparo varias tiendas de una ruta y veo cuáles suben, consolido el despacho en un solo viaje."
- *Confianza:* "No me sirve un número pelado. Necesito ver el porqué y poder filtrar y exportar. Si no lo puedo explicar, no lo uso."

**Hallazgos clave**
- Unidad de análisis: **varias tiendas / la red**. Horizonte: **días**.
- Requisito fuerte de UX: **comparación multi-tienda, filtros, exportación y explicabilidad**.
- Los **feriados regionales** son un factor que su herramienta actual no distingue.
→ Alimenta la persona **Diego Peñafiel**. Justifica la pantalla de *Comparación*.

---

## Entrevista P4 — Rol: Jefe de Compras
**Participante proxy:** compañera con perfil administrativo (rol asignado). **Duración:** 15 min.

**Resumen de respuestas**
- *Día típico:* "Negocio con proveedores. Defino cuánto compramos por familia, muchas veces por región, no por tienda."
- *Cómo decide hoy:* "Con promedios históricos. Pero el promedio no me dice qué pasa cuando lanzo una promoción, y ahí es donde más plata se mueve."
- *Lo más difícil:* "Comprometer volumen. Si me equivoco no es una percha vacía, es un contenedor entero mal calculado."
- *Qué haría distinto:* "Si proyecto la demanda del próximo mes por familia, negocio mejor el volumen y el precio. Y si pudiera simular el efecto de una promo antes de lanzarla, sería enorme."
- *Confianza:* "Me da igual el detalle de una tienda. Quiero la tendencia agregada y que sea creíble mes a mes."

**Hallazgos clave**
- Grano: **familia / región agregada**. Horizonte: **semanal / mensual**.
- Necesidad diferencial frente a Excel: **simular el efecto de `onpromotion`** y ver **tendencia agregada**.
- No le interesa el detalle por tienda — dato de diseño importante para no saturarla.
→ Alimenta la persona **Marta Cedeño**. Justifica la pantalla de *Contexto / tendencia agregada*.

---

## Entrevista P5 — Rol: Jefe de Compras (perspectiva financiera)
**Participante proxy:** compañero con interés en finanzas (rol asignado). **Duración:** 13 min.

**Resumen de respuestas**
- *Lo más difícil:* "El dinero inmovilizado. Comprar de más es capital dormido en bodega; comprar de menos es venta perdida y proveedor molesto."
- *Sobre factores externos:* "El precio del petróleo mueve el consumo en Ecuador porque estamos dolarizados. Nadie mete eso en el cálculo de compras, pero importa."
- *Qué haría distinto:* "Comprometería volumen con más seguridad si la proyección incluyera esos factores de contexto."
- *Confianza:* "Que la proyección explique de qué depende. Si me dice que considera promociones y contexto económico, me convence más."

**Hallazgos clave**
- Confirma la dimensión **financiera** de la decisión de compra (capital inmovilizado vs. venta perdida).
- Valida que incluir **`dcoilwtico` (precio del petróleo)** como factor tiene sentido de negocio, no solo estadístico — refuerza la decisión de mantenerlo como feature (contrato C2).
→ Refuerza a **Marta** y da soporte de negocio a una decisión técnica del pipeline.

---

## Tabla resumen de participantes

| # | Rol representado | Perfil del proxy | Duración | Persona que alimenta |
|---|---|---|---|---|
| P1 | Gerente de sucursal | Compañero de clase | 14 min | Rosa |
| P2 | Gerente de sucursal | Compañero de clase | 12 min | Rosa (refuerzo) |
| P3 | Analista de logística | Compañero de ingeniería | 16 min | Diego |
| P4 | Jefe de compras | Compañera de administración | 15 min | Marta |
| P5 | Jefe de compras | Compañero de finanzas | 13 min | Marta (refuerzo) |

## Hallazgos transversales (los 3 roles)

1. **Todos deciden hoy con promedios o corazonada** — ese es el estado que la herramienta viene a reemplazar (coincide con el JTBD común de `03_jtbd.md`).
2. **Todos piden explicabilidad**, incluso el perfil menos técnico: quieren ver *por qué* sube o baja (feriado, quincena, promoción, contexto económico).
3. **El grano cambia por rol**: tienda / red / familia-región. Esto es lo que fundamenta las tres pantallas del prototipo.
4. **Los feriados aparecen en los tres**, y el matiz regional/local es real → valida el trabajo de resolución de `holidays_events` del pipeline.
5. **El efecto de las promociones y del precio del petróleo** son señales que los usuarios reconocen como relevantes → respaldo de negocio para los features `onpromotion` y `dcoilwtico`.
