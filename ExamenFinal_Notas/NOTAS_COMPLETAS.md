# Notas completas · Examen final

**Rubén David Rodríguez Treviño** (A01198984) · Soporte analítico para la toma de decisiones (TI2006B, Gpo 301)

Todo en una sola página para buscar rápido con **Ctrl + F** (o Cmd + F).

| # | Tema | Saltar a |
|---|---|---|
| 1 | El reto OT Consulting | [Ir](#1-el-reto-ot-consulting) |
| 2 | CRISP-DM | [Ir](#2-crisp-dm) |
| 3 | Las 5 etapas del reto y las evidencias | [Ir](#3-las-5-etapas-del-reto-y-las-evidencias) |
| 4 | Kimball y modelo dimensional | [Ir](#4-kimball-y-modelo-dimensional) |
| 5 | Arquitectura de BI | [Ir](#5-arquitectura-de-bi) |
| 6 | Métricas, indicadores y KPIs | [Ir](#6-métricas-indicadores-y-kpis) |
| 7 | Visualización, dashboards e historias | [Ir](#7-visualización-dashboards-e-historias) |
| 8 | Plataformas de BI y Gartner | [Ir](#8-plataformas-de-bi-y-gartner) |
| 9 | Metadatos e IA | [Ir](#9-metadatos-e-ia) |
| 10 | Tipos de analítica y tendencias | [Ir](#10-tipos-de-analítica-y-tendencias) |
| 11 | Números clave | [Ir](#11-números-clave) |
| 12 | Trampas | [Ir](#12-trampas) |

---

## 1. El reto OT Consulting

**Reto oficial (Canvas):** generar "conocimiento de valor" para los administradores de OT Consulting México con BI y analítica, enfocado en integrar sus indicadores.

**En fácil:** OT es como una renta de coches. Los coches son sus consultores. Cada coche cuesta todos los meses (sueldo), pero solo deja dinero cuando está rentado (asignado a un proyecto que se cobra). Un coche parado es la **banca**: cuesta y no deja nada.

| Pregunta | Respuesta |
|---|---|
| ¿Qué es OT? | Consultora mexicana de TI, fundada en 2003 en Monterrey. Oracle Gold Partner (OT = Oracle Technology). Implementa el ERP de Oracle en la nube, da soporte por pólizas y revende soluciones de IA. |
| ¿Tamaño y clientes? | ~100 colaboradores. Clientes: Metalsa, Daltile, Allegion, Fanosa, Parker, entre otros. |
| ¿Cómo gana dinero? | Vende talento, no productos: la gente es ~99% de su costo. |
| ¿Cómo cotiza? | Semanas del proyecto × 40 h × tarifa del rol. |
| ¿Qué margen busca? | 20 a 30% sobre el costo. +15 a 20% si el proyecto es complejo (riesgo). +3 a 5% de comisión si un socio lo recomendó. |
| ¿Tarifas actuales? | Desarrollo 30-35 USD/h · Senior 40-50 · Gerente de proyecto 55-70 · Consultor de IA ~200. Antes cobraban ~100 USD/h. |
| ¿Problema 1? | **Flujo de caja:** factura al terminar el primer mes y los clientes grandes pagan hasta 120 días después. Paga ~150 días de nómina sin cobrar. |
| ¿Problema 2? | **Presión en tarifas:** bajaron de ~100 a 40-50 USD/h. |
| ¿Problema 3? | **Banca:** consultor sin proyecto sigue cobrando sueldo y OT no factura nada por él. |
| ¿Problema 4? | **Información dispersa:** antes en Excel, ahora migrando a una app interna (HTML + Firebase/Firestore, NoSQL). |
| ¿Quién usa la solución? | El **director general**. Recursos Humanos mantiene los datos. Operaciones valida planes y horas. |
| ¿Qué herramienta usaban? | Un dashboard muy básico en la app (activos, bajas, género) que "no ayuda a decidir", más Excel y los análisis del CRM. |

**Las 3 necesidades del director (apréndelas tal cual):**

| # | Necesidad | En fácil |
|---|---|---|
| 1 | Qué consultores tiene, qué habilidades dominan y cuánto cuesta cada uno | **¿Quién?** |
| 2 | En qué proyecto está cada uno, hasta cuándo, y quién se va a quedar en banca | **¿Dónde?** |
| 3 | El margen esperado de los proyectos que se cotizan y cierran (el real queda para fase 2) | **¿Cuánto deja?** |

Extras que pidió: % de la nómina asignada a proyectos, top 10 de consultores que más utilidad dejan (para bonos), facturación proyectada y elegir una fecha para ver quién se libera.

**Hallazgo de fondo:** la app sabe cuánto **cuesta** cada persona, pero no cuánto **genera**. Proyectos y asignaciones no tienen monto, horas ni tarifa. Por eso todo lo de dinero se calculó con **3 escenarios: 40, 45 y 50 USD/h**.

**Qué entregamos:** análisis de brechas + reglas de captura, modelo dimensional (Kimball) y una **app web en Python (Dash)** con 4 vistas: Dirección, Operación, Cotizador, Calidad y captura → https://ot-banca-proyectos.onrender.com

**Criterios de aceptación (Etapa 1):**

| Criterio | ¿Lo cumple la app? |
|---|---|
| Ver en una pantalla consultores, habilidades, costo y asignación, sin Excel | Sí (vista Operación) |
| Elegir una fecha y saber quién queda libre | Sí (liberación 30/60/90 y línea de tiempo) |
| Ver % de nómina asignada y cuánto cuesta lo que no | Sí (vista Dirección) |
| Ver el margen de cada proyecto | Con escenarios de tarifa (falta la tarifa real) |

> **Frase para el examen:** "OT vende el tiempo de su gente, así que cada consultor sin proyecto es sueldo pagado sin cobrar. Le dimos al director en un solo lugar quién tiene, dónde está y cuánto le deja, y encontramos que el problema más caro no es la tarifa sino la banca: 22 personas que cuestan $1.42 M al mes."

---

## 2. CRISP-DM

**Qué es:** la metodología estándar para proyectos de datos (Cross-Industry Standard Process for Data Mining). 6 fases que forman un **ciclo**: si algo sale mal, regresas. La pidió el socio formador.

**En fácil:** como cocinarle a un cliente: preguntas qué quiere, revisas el refri, lavas y cortas, cocinas, el cliente prueba, sirves.

```mermaid
flowchart TB
  A["1 · Entendimiento del negocio (Etapa 1)"] --> B["2 · Entendimiento de los datos (Etapa 2)"]
  B --> C["3 · Preparación de los datos (Etapa 3)"]
  C --> D["4 · Modelado (Etapas 4 y 5)"]
  D --> E["5 · Evaluación (reunión con OT, 25 nov)"]
  E --> F["6 · Despliegue (app Dash + ETL cada lunes)"]
  E -. ajustes .-> A
```

| Fase (inglés) | En la cocina | Qué hicimos con OT |
|---|---|---|
| 1. Entendimiento del negocio (Business Understanding) | Preguntar qué quiere comer | Entrevista al director, sus 3 necesidades, criterios de aceptación, objetivo del reto |
| 2. Entendimiento de los datos (Data Understanding) | Abrir el refri y ver qué está echado a perder | Extraje 9 colecciones de Firestore → 11 CSV. Perfil columna por columna (pandas) e integridad con SQL. Encontré fechas de relleno, roles PENDIENTE y que no hay tarifas |
| 3. Preparación de los datos (Data Preparation) | Lavar, cortar y tirar lo podrido | Limpieza con reglas de OT: cada problema quedó corregido, eliminado, estimado o marcado. Tabla acondicionada 76 × 51 con semáforo |
| 4. Modelado (Modeling) | Cocinar | Modelo dimensional con Kimball: constelación **propuesta** (lógico) y **estrella implementada** (físico) en SQLite con 9 tablas; consultas SQL para las 12 preguntas |
| 5. Evaluación (Evaluation) | El cliente prueba | Reunión con OT (25 nov): factor administrativo de 1.20 a 1.25, cotizador, simulador de dedicación, campos obligatorios. Validamos llaves y reconstrucción de la tabla |
| 6. Despliegue (Deployment) | Servir | App web con 4 vistas + scripts para que se actualice sola desde Firebase cada lunes |

| Pregunta típica | Respuesta |
|---|---|
| ¿Diferencia entre fase 2 y 3? | En la 2 **descubres** los problemas; en la 3 los **arreglas**. |
| ¿Qué fase enfatiza la Evidencia 2? | **Despliegue**: ahí "vendes" los atributos de tu solución. |
| ¿Por qué es un ciclo? | Porque la evaluación del cliente te regresa a ajustar (ej.: OT cambió el factor a 1.25 y hubo que recalcular). |

---

## 3. Las 5 etapas del reto y las evidencias

**En fácil:** construir una casa. Etapa 1 platicar con el cliente · Etapa 2 inspeccionar el terreno · Etapa 3 limpiar el terreno · Etapa 4 hacer el plano · Etapa 5 construir y amueblar.

### Etapa 1 · Justificación y planeación

| Pidió la maestra | Qué hicimos |
|---|---|
| Entrevista al socio: empresa, área, forma de operar, cómo se generan los datos, necesidades, herramienta actual, recursos tecnológicos, beneficios | Sesión presencial con el director y fundador. Acceso a una copia de la app en entorno de pruebas; la revisamos módulo por módulo |
| Documento: objetivo, descripción de la empresa, necesidades/problemáticas, etapas del reto | Objetivo, descripción de OT, problemáticas, análisis de brechas, usuario principal, criterios de aceptación y plan con CRISP-DM |

| Concepto | Qué es |
|---|---|
| Análisis de brechas | Qué se puede calcular hoy con la app y qué no (y qué datos faltan) |
| Recursos tecnológicos de OT | Google Workspace (Drive), CRM, app en HTML + Firebase, entorno de pruebas |
| Beneficios para OT | Ver talento y asignaciones en un lugar, anticipar banca, conocer utilidad esperada, identificar a los más rentables para bonos, saber qué datos capturar |

### Etapa 2 · Análisis y exploración de los datos (individual)

| Pidió | Qué hice / encontré |
|---|---|
| Explorar archivo por archivo, columna por columna (Python, SQL) | Extraje 9 colecciones (corte 16 nov 2026) → 11 CSV. Función `perfil()` para nulos, relleno, distintos y espacios. SQL con `LEFT JOIN ... WHERE ... IS NULL` para buscar huérfanos |
| Objeto de estudio | El costo de la nómina de OT y qué parte está asignada a proyectos que se cobran. **Hecho:** la asignación de una persona a un proyecto (quién, dónde, cuánto tiempo, costo y tarifa) |
| Metadata | Matriz de cada tabla: llaves (PK, FK), métricas y atributos |
| Errores, faltantes, inconsistencias | Ver tabla abajo |
| Reglas de negocio | De OT + propuestas para los datos (ver abajo) |
| Preguntas detonadoras | 12 preguntas en 4 grupos (ver [sección 6](#las-12-preguntas-detonadoras-y-su-respuesta)) |
| Métricas e indicadores | Existentes vs. faltantes (ver sección 6) |
| Atributos adicionales | Código, tipo, monto, horas y moneda del proyecto; horas/% dedicación y tarifa en asignación; tarifa estándar del rol; es_facturable; fecha de evaluación de habilidades; días de crédito del cliente |

**Privacidad:** no extraje contraseñas, domicilios, datos médicos ni beneficiarios. RFC, CURP, NSS, email y teléfono se convirtieron en banderas **1/0** (solo dicen si existe el dato).

**Validación de la extracción:** 107 colaboradores · 1,539 registros de habilidades · 31 asignaciones · $4,494,486.65 de sueldo integrado · $567,915.55 de costo de equipos. Coincidió con la app.

| Error encontrado | Cuántos |
|---|---|
| Asignaciones con fecha de relleno 1990-01-01 | 21 de 31 |
| Asignaciones con rol PENDIENTE | 29 de 31 |
| Asignaciones sin fecha de fin | 24 de 31 |
| Activos con puesto PENDIENTE | 29 de 75 |
| Activos sin departamento | 64 de 75 |
| Activos con costo en cero | 5 |
| Activos sin habilidades registradas | 28 |
| Proyectos sin fecha de fin / sin inicio / sin gerente | 9 / 6 / 6 de 12 |
| Activos de cómputo con costo en cero | 70 de 123 |
| Bajas sin fecha de salida / con sueldo todavía | 18 / 12 de 32 |
| Asignaciones "En curso" con proyecto "Por iniciar" | 18 |
| Nombres mal escritos | "Méxcio", "Mèxico", marcas con varias formas |
| Lo más grave (estructura) | Proyectos sin código único, tablas ligadas por **nombre**, PENDIENTE aceptado como valor, campos importantes no obligatorios |

### Etapa 3 · Tratamiento y acondicionamiento (ETL)

| Pidió | Qué hicimos |
|---|---|
| Métodos de corrección | Cada problema terminó en 1 de 4 resultados (tabla abajo) |
| Fórmulas de atributos nuevos | Costo mensual, costo por hora, tarifa mínima, ingreso y margen en 3 escenarios, estado de banca, semáforo |
| Metadata de la tabla acondicionada | Archivo `metadata_tabla_acondicionada.csv` (columna, tipo, descripción, origen, % vacío) |
| Evidencia en código | Notebook de limpieza + `bitacora_limpieza.csv` |

| Resultado | Qué significa | Ejemplos |
|---|---|---|
| **Corregido** | El dato estaba mal y se arregló | 57 fechas de relleno → vacías, 49 textos con espacios, país mal escrito, 12 formas de marca → 5, código a cada proyecto (P001…) |
| **Eliminado** | El registro no tenía sentido | 263 registros de habilidades (253 de bajas + 10 de personas inexistentes) |
| **Estimado** | No existía, se dedujo con una regla de OT | Departamento por su puesto, tipo de proyecto por su nombre, rol = puesto, dedicación (consultor 100%, gerente 25%) |
| **Marcado** | Falta y solo OT lo puede capturar | Activos sin puesto, costos en cero, asignaciones sin horas ni tarifa |

| Decisión clave | Regla |
|---|---|
| ¿Quién es facturable? | PENDIENTE **con** proyecto = consultor (inferido). PENDIENTE **sin** proyecto = "banca por confirmar" |
| ¿Dinero? | No se inventa: 3 escenarios de tarifa (40, 45, 50 USD/h) |
| ¿Margen? | Se corrigió a **sobre el costo** (así lo mide OT) |

**Tabla acondicionada:** 76 renglones × 51 columnas. Cada renglón = un colaborador activo en una asignación; quien no tiene proyecto aparece una vez (para no perder la banca). Trae **semáforo**: verde ≥ 80% de campos clave, amarillo 50-79%, rojo < 50%.

### Etapa 4 · Diseño del modelo dimensional lógico

| Pidió | Qué hicimos |
|---|---|
| Pasos de Kimball | Proceso → grano → dimensiones → hechos (ver [sección 4](#4-kimball-y-modelo-dimensional)) |
| Objeto de estudio y granularidad | Costo de la nómina asignada. Grano de Fact_Asignacion: colaborador × proyecto × mes |
| Métricas y dimensiones | Horas, % dedicación, costo, ingreso, margen / Colaborador, Proyecto, Cliente, Tiempo, Rol |
| Dibujo del modelo (con herramienta) | draw.io: modelo relacional sugerido, constelación y estrella de Fact_Asignacion |

Diagramas: [estrella de Fact_Asignacion](../Etapa4_OT/estrella_fact_asignacion.png) · [modelo dimensional completo](../Etapa4_OT/modelo_dimensional_logico.png) · [modelo relacional sugerido](../Etapa4_OT/modelo_relacional_sugerido.png)

### Etapa 5 · Modelo físico y mecanismos de análisis

**1a parte (modelo físico + consultas)**

| Pidió | Qué hicimos |
|---|---|
| Consultas por cada dimensión para responder las preguntas | 9 tablas en SQLite + consultas SQL de las 12 preguntas |
| Valores distintos de cada dimensión (> 10 se describen; fechas = rango) | Documentado: ej. dim_cliente 9 valores (8 clientes + "Sin cliente"); dim_fecha del 1 ene 2025 al 31 dic 2028 |
| Solución replicable en la arquitectura del cliente | Pipeline desde Firebase: `extraer_firebase.py` → limpieza → estrella → `datos_tablero.json`; `actualizar_tablero.py` corre todo; programado cada lunes |

Pruebas: (1) ninguna llave foránea rota; (2) al volver a unir las tablas sale la tabla acondicionada completa (76 × 51) sin diferencias.

**2a parte (visualización)**

| Pidió | Qué hicimos |
|---|---|
| Elegir Tableau, Power BI o Python | **Python (Dash)**: hay Macs en el equipo (Power BI Desktop es de Windows) y Tableau Public no conecta directo a la base |
| Tablas conectadas, origen y preparación | 9 tablas del modelo cargadas con `cargar_bd.py` (SQLite; probado también en PostgreSQL 16) |
| Tipo de unión hecho-dimensiones | **INNER JOIN con llaves sustitutas**, relación muchos a uno. Registros "Sin asignación"/"Sin cliente" con llave 0 y "Sin fecha" con -1 para no perder filas. Vista `v_asignacion` |
| Métricas de origen vs calculadas | Origen: sueldo integrado, fechas, nivel de habilidad. Calculadas: costo mensual, costo/hora, horas, ingreso, margen, utilidad |
| Dashboards + historia | 4 vistas en orden de historia: Dirección → Operación → Cotizador → Calidad y captura |
| Compartir con 3 personas | 3 estudiantes dieron retro (redacción de un gráfico, más claridad, títulos que no se actualizan) |

### Evidencias

| Evidencia | Qué es | Peso |
|---|---|---|
| Evidencia 1 | Video individual (8-12 min) de las etapas 1 a 4, desde el repo individual. Subcompetencias STI0203 y STI0202 | 20% (plan de evaluación) |
| Evidencia 2 | Reporte final individual con CRISP-DM + Kimball + pensamiento científico (hallazgos, propuestas, conclusión individual) | 40% (plan de evaluación) |
| Examen final | Este examen | 10% (grupo en Canvas) |

---

## 4. Kimball y modelo dimensional

**En fácil:** un ticket del Oxxo. Los **números** del ticket (cantidad, total) son la tabla de **hechos**. El **contexto** (quién, qué producto, qué tienda, qué día) son las **dimensiones**. Cada dimensión es una forma de "cortar" los números.

| Pregunta | Respuesta |
|---|---|
| ¿Qué es Kimball? | Metodología para diseñar almacenes de datos con **modelos dimensionales** (hechos + dimensiones), pensados para analizar rápido |
| ¿Por qué "estrella"? | El hecho queda al centro y las dimensiones alrededor como picos |
| ¿Qué es el grano? | Qué representa **un renglón** de la tabla de hechos |
| Grano de Fact_Asignacion | **Lógico (propuesto):** un colaborador en un proyecto en un mes. **Físico (implementado):** un colaborador activo en una asignación a la fecha de corte (16 nov 2026). Ver [lógico vs. físico](#modelo-lógico-propuesto-vs-modelo-físico-implementado) |

### Los 4 pasos de Kimball (en este orden)

| Paso | En OT |
|---|---|
| 1. Elegir el proceso de negocio | La asignación de colaboradores a proyectos y su costo |
| 2. Declarar el grano | Colaborador × proyecto × mes |
| 3. Identificar las dimensiones | Colaborador, Proyecto, Cliente, Tiempo, Rol (y Habilidad) |
| 4. Identificar los hechos | Horas, % dedicación, costo, ingreso, margen |

El grano va antes que todo: sin saber qué es un renglón, mezclas niveles de detalle y los totales salen mal.

### Vocabulario

| Término | En fácil | En OT |
|---|---|---|
| Tabla de hechos | Los números del negocio + llaves a las dimensiones | Fact_Asignacion (horas_mes, costo, ingreso, margen) |
| Dimensión | El contexto para filtrar y agrupar (quién, qué, cuándo, dónde) | Dim_Colaborador, Dim_Proyecto, Dim_Cliente, Dim_Tiempo, Dim_Rol |
| Llave natural (NK) | El ID que ya traía el sistema, como tu matrícula | id_otc (OTC003…OTC107) |
| Llave sustituta (SK) | Número interno que pone el almacén, como tu número de lista | sk_colaborador |
| Dimensión degenerada | Un ID que se queda en el hecho sin tabla propia, como el folio del ticket | id_oportunidad_crm (propuesta, fase 2 con CRM) |
| Dimensión conformada | La misma dimensión compartida por varios hechos | Colaborador y Tiempo (en la constelación propuesta) |
| Role-playing | Una sola dimensión que juega varios papeles | dim_fecha como fecha de inicio, fin y corte (**implementado**) |
| SCD tipo 2 | No borrar lo viejo: si algo cambia, agregas un renglón nuevo con fechas | Dim_Colaborador con vigente_desde, vigente_hasta, es_actual (**solo propuesto**, no implementado) |
| SCD tipo 1 | Sobrescribir (se pierde la historia) | (no lo usamos para puesto) |
| Tabla puente | Resuelve "muchos a muchos" | puente_colaborador_habilidad (1,276 registros) |
| Constelación | Varias tablas de hechos que comparten dimensiones | 4 hechos de OT |
| Matriz bus | Tabla hechos × dimensiones que muestra cuál usa cuál | Etapa 4 |
| Data mart | Parte del almacén para un área | People, Operación, CRM_Clientes |

### Los 4 hechos de la constelación (modelo lógico propuesto; solo Fact_Asignacion se implementó)

| Hecho | Grano (un renglón es…) | Data mart |
|---|---|---|
| Fact_Asignacion | un colaborador en un proyecto en un mes | Operación |
| Fact_CostoColaborador | un colaborador en un mes | People |
| Fact_Habilidad | un colaborador con una habilidad en una evaluación | People |
| Fact_Proyecto | un proyecto vendido (fase 2, con el CRM) | CRM_Clientes |

### Matriz bus (modelo lógico propuesto)

| | Colaborador | Tiempo | Proyecto | Cliente | Rol | Habilidad |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Fact_Asignacion | X | X | X | X | X | |
| Fact_CostoColaborador | X | X | | | | |
| Fact_Habilidad | X | X | | | | X |
| Fact_Proyecto | | X | X | X | | |

### Comparaciones que preguntan

| Comparación | Diferencia | Qué elegimos y por qué |
|---|---|---|
| Estrella vs. copo de nieve | Estrella: dimensiones desnormalizadas (puesto y depto dentro de Dim_Colaborador). Copo: se separan en sub-tablas | **Estrella**: menos joins, más fácil en la herramienta de BI |
| Una estrella vs. constelación | Una estrella = un proceso. Constelación = varios procesos que comparten dimensiones | **Lógico: constelación** (si metes el costo mensual en Fact_Asignacion y alguien está en 2 proyectos, su sueldo se suma doble). **Físico: estrella** con lo que se podía construir hoy; el doble conteo se evitó con `cuenta_persona` y `dedicacion` |
| Relacional normalizado vs. dimensional | Normalizado (3FN): no repite datos, para **capturar** (OLTP). Dimensional: para **consultar** rápido (OLAP) | Los dos: relacional para arreglar la app, dimensional para analizar |
| Modelo lógico vs. físico | Lógico = el plano (qué tablas y relaciones). Físico = construido en una base, con tipos de dato, llaves, restricciones e índices | Lógico en Etapa 4 (draw.io), físico en Etapa 5 (SQLite, `modelo_fisico.sql`) |

**Ejemplo rápido:** un gerente en 2 proyectos → **2 renglones** en fact_asignacion (uno por proyecto, cada uno con dedicación 0.25) y, en el diseño lógico, **1 renglón** en Fact_CostoColaborador por mes.

### El modelo físico (9 tablas)

| Tabla | Registros | Qué guarda |
|---|---:|---|
| fact_asignacion | 76 | Colaboradores activos y sus asignaciones (sin proyecto → "Sin asignación") |
| dim_colaborador | 75 | Quién es, costo y estado (asignado, en banca, por confirmar, no facturable) |
| dim_proyecto | 13 | 12 proyectos + "Sin asignación" |
| dim_cliente | 9 | 8 clientes + "Sin cliente" |
| dim_fecha | 1,462 | Calendario 2025-2028 + "Sin fecha" |
| dim_detalle_asignacion | 16 | Rol y situación (indefinida, vigente, ventana de liberación) |
| dim_calidad | 18 | Semáforo y campos faltantes |
| dim_habilidad | 71 | Catálogo de habilidades |
| puente_colaborador_habilidad | 1,276 | Nivel (1 a 4) de cada persona en cada habilidad |

Reglas CHECK: el semáforo solo acepta Verde, Amarillo o Rojo; el nivel de habilidad va de 1 a 4. SQLite porque corre en Colab sin instalar nada; el SQL se lleva a BigQuery o PostgreSQL con pocos cambios.

### Modelo lógico (propuesto) vs. modelo físico (implementado)

**Verificado contra `Etapa5_OT/modelo_fisico.sql` y `datos_transformados/`.** La constelación de 4 hechos fue el **diseño lógico** de la Etapa 4 (lo ideal a futuro). Lo que **construimos** en la Etapa 5 fue **una estrella**: 1 tabla de hechos + 7 dimensiones + 1 tabla puente.

| Punto | Modelo lógico (Etapa 4, propuesta) | Modelo físico (Etapa 5, implementado) |
|---|---|---|
| Forma | **Constelación**: 4 hechos que comparten Colaborador y Tiempo | **Estrella**: `fact_asignacion` al centro + tabla puente para habilidades |
| Tablas de hechos | Fact_Asignacion, Fact_CostoColaborador, Fact_Habilidad, Fact_Proyecto | **Solo `fact_asignacion`** (76 renglones) |
| Dimensiones | Colaborador (SCD 2), Proyecto, Cliente, Tiempo, Rol, Habilidad | **7**: dim_colaborador, dim_proyecto, dim_cliente, dim_fecha, dim_detalle_asignacion, dim_calidad, dim_habilidad |
| Habilidades | Fact_Habilidad (colaborador × habilidad × evaluación) | **`puente_colaborador_habilidad`** (1,276) entre dim_colaborador y dim_habilidad |
| Rol | Dim_Rol con tarifa estándar | Dentro de **dim_detalle_asignacion** (rol_en_proyecto, rol_origen) |
| Grano del hecho | Colaborador × proyecto × **mes** | **Un colaborador activo en una asignación a la fecha de corte (16 nov 2026)**. Quien no tiene proyecto aparece una vez con sk_proyecto = 0. Es una foto (snapshot), no una serie mensual |
| Tiempo | Dim_Tiempo role-playing | **dim_fecha** diaria 2025-2028 (sk = AAAAMMDD, −1 = sin fecha), usada **3 veces**: sk_fecha_inicio, sk_fecha_fin, sk_fecha_corte (role-playing **sí implementado**) |
| SCD tipo 2 | Propuesto en Dim_Colaborador (vigente_desde, vigente_hasta, es_actual) | **No implementado**: dim_colaborador no tiene esas columnas (con una sola foto no hay historia que guardar) |
| Dimensión degenerada | id_oportunidad_crm y estado_banca en el hecho | id_oportunidad_crm **no existe** (el CRM quedó para fase 2). estado_banca quedó **en dim_colaborador** |
| Fact_Proyecto (CRM) | Propuesto para fase 2 | No implementado |
| Horas, tarifa, ingreso, margen | Columnas que OT debe capturar | **Estimados** con supuestos: dedicación (100% / 25%), 176 h y escenarios de 40/45/50 USD/h |

**Llaves del modelo físico:**

| Tipo de llave | Dónde |
|---|---|
| Sustituta (PK) | `sk_colaborador`, `sk_proyecto`, `sk_cliente`, `sk_fecha`, `sk_detalle_asignacion`, `sk_calidad`, `sk_habilidad`; en el hecho, `id_hecho` |
| Natural (UNIQUE) | `id_colaborador` (OTC###), `codigo_proyecto` (P###), `codigo_cliente` (C####), `codigo_habilidad` |
| Foránea (FK) | En `fact_asignacion`: sk_colaborador, sk_proyecto, sk_cliente, sk_fecha_inicio, sk_fecha_fin, sk_fecha_corte, sk_detalle_asignacion, sk_calidad |
| Compuesta | PK del puente: (sk_colaborador, sk_habilidad) |
| Registros "comodín" | sk 0 = "Sin asignación" / "Sin cliente" / "No aplica"; sk −1 = "Sin fecha" (para que el INNER JOIN no tire filas) |

**Cardinalidades:** dimensión → hecho = **1:N** (un colaborador puede tener varias filas en el hecho; cada fila apunta a un solo colaborador). Colaborador ↔ habilidad = **N:M**, resuelta con el puente (1:N de cada lado).

**¿Cómo evitamos duplicar el costo de un colaborador?**

| Mecanismo | Cómo funciona |
|---|---|
| `cuenta_persona` | Vale 1 solo en el primer renglón de cada persona (suma 75 en 76 renglones). Para sumar nómina o contar gente se usa esta bandera |
| `dedicacion` | El gerente en 2 proyectos tiene 0.25 en cada uno; su costo de asignación es 176 × 0.25 × costo/hora por proyecto, no su sueldo completo dos veces |
| `costo_banca_mes` | Solo se llena para quien está en banca |

**¿Cómo comprobamos que no perdimos registros?** (1) Ninguna llave foránea rota. (2) Al volver a unir hecho + dimensiones se reconstruye la tabla acondicionada completa (76 × 51) sin diferencias. (3) La vista `v_asignacion` tiene los mismos 76 registros que el hecho. (4) En la Etapa 2, los totales extraídos coincidieron con la app (107 colaboradores, 1,539 habilidades, 31 asignaciones, sueldo total).

> **Respuesta modelo:** "En el modelo lógico propusimos una constelación de 4 hechos que comparten Colaborador y Tiempo, porque OT tiene varios procesos con distinto grano. En el modelo físico implementamos la parte que se podía construir con los datos de hoy: una estrella con `fact_asignacion` y 7 dimensiones, más una tabla puente para habilidades. Los otros hechos y el SCD tipo 2 quedaron como propuesta para cuando OT capture historia y datos del CRM."

---

## 5. Arquitectura de BI

**En fácil:** el agua de una casa. Pozo (fuentes) → planta que limpia (ETL) → tinaco (almacén) → tubería a cada cuarto (data marts) → la regla de que todas las llaves den la misma agua (modelo semántico) → la llave (dashboard). Las **etiquetas** de cada tubería son los metadatos.

```mermaid
flowchart TB
  F["1 · Fuentes OLTP: app de RH en Firebase, Excel, CRM (fase 2)"] --> E["2 · ETL en Python: extrae, limpia, valida, carga cada lunes"]
  E --> W["3 · Data warehouse con fecha_carga (BigQuery; prototipo SQLite)"]
  W --> M["Data marts: People, Operación, CRM_Clientes"]
  M --> S["4 · Modelo dimensional (Kimball) + modelo semántico"]
  S --> P["5 · Presentación: Dirección, Operación, Cotizador, Calidad"]
  MD["Metadatos: técnicos, de negocio, catálogo"] -.-> E
  MD -.-> W
  MD -.-> S
```

| Capa | Qué es | En OT |
|---|---|---|
| 1. Fuentes de datos (OLTP) | Sistemas operacionales donde nace el dato: ERP, CRM, Excel, APIs. Data lake opcional | App de RH en Firebase (Firestore, NoSQL), sus exportes a Excel, CRM a futuro |
| 2. Integración y procesamiento (ETL/ELT) | Extraer, transformar (limpiar con reglas) y cargar. Define la **reproducibilidad** | Script de Python, cuenta de solo lectura, misma limpieza del notebook, cada lunes |
| 3. Almacén (Data Warehouse) y Data Marts | DWH: repositorio central con historia. Data mart: subconjunto por área | Almacén con fecha_carga. Marts: People, Operación, CRM_Clientes |
| 4. Modelado (OLAP) | Modelo dimensional (estrella o copo) + **modelo semántico** (reglas, jerarquías y cálculos tipo DAX) | Estrella implementada (constelación propuesta) + fórmulas oficiales (costo/hora, margen) iguales en todo |
| 5. Metadatos | "Datos sobre los datos", columna vertebral del gobierno del dato | Técnicos (tipos, linaje), de negocio (qué es banca o margen), catálogo |
| 6. Presentación y consumo | Visualización: reportes y tableros (Power BI, Tableau, Qlik) | App Dash: Dirección, Operación, Cotizador, Calidad y captura |

### ETL automatizado (cómo lo propusimos)

| Paso | Qué hace |
|---|---|
| 1. Programar | GitHub Actions o Cloud Scheduler, cada lunes a las 6 am |
| 2. Extraer | Lee Firebase con cuenta de **solo lectura** (rol Cloud Datastore Viewer). No saca contraseñas, RFC, CURP, direcciones ni datos médicos |
| 3. Transformar | Mismas funciones del notebook: fechas de relleno → vacías, quitar PENDIENTE, sueldos en 0 = faltantes, ligar por código |
| 4. Validar | Si el total de activos o de sueldos no cuadra con la app, **no carga**, manda aviso y conserva la última versión buena |
| 5. Cargar | Al almacén con tablas de hechos y dimensiones + columna `fecha_carga` (historia semanal) |
| 6. Bitácora | Fecha, registros leídos, cargados y errores |
| 7. Actualizar tablero | El director ve datos nuevos sin que nadie prepare archivos |

| Pregunta | Respuesta |
|---|---|
| ¿Objetivo del ETL? | Que los datos lleguen limpios, organizados y con los mismos cálculos cada vez |
| ¿Por qué es importante? | Sin limpiar, el tablero diría "45 sin asignación" (había administrativos mezclados; la banca real era 22) o sueldos en cero bajarían el promedio. Además las cargas semanales crean historia |
| ¿Por qué solo lectura? | Para no modificar ni dañar la app ni los datos de OT; solo copia |
| ¿Para qué fecha_carga? | Guarda una foto por semana: se ve cómo evoluciona la banca y se puede predecir |

### Las 6 preguntas de la Actividad 9

| Pregunta | Respuesta |
|---|---|
| 1. Elementos de la arquitectura para OT | Fuentes/sistemas operativos, ETL, data warehouse, metadatos, modelo semántico, data marts y aplicaciones (dashboard, reportes, consultas, OLAP, minería) |
| 2. ¿Dónde van las fuentes? ¿Otra fuente? | Al inicio, en los sistemas operacionales; el ETL solo las lee. Fuente nueva: el **CRM comercial** (tarifas, cotizaciones, montos) y a futuro un registro de horas trabajadas |
| 3. ETL automatizado, objetivo e importancia | Ver tabla de arriba |
| 4. ¿Dónde va el modelo multidimensional? ¿Qué columnas agregarías? | En el data warehouse y los data marts. Fact_Asignacion: horas_asignadas, pct_dedicacion, costo_total, tarifa_hora, ingreso, margen, margen_pct. Fact_Proyecto: id_oportunidad_crm, monto_vendido, horas_vendidas, costo_estimado, margen_esperado. Dim_Rol: tarifa_estandar_hora. Dim_Proyecto: codigo_proyecto, tipo_proyecto, moneda. Dim_Cliente: dias_credito |
| 5. ¿Dónde van los modelos relacionales normalizados? ¿Cuáles son hechos? | En los sistemas operacionales y en el área de preparación del ETL. Hechos en los datos actuales: asignaciones, matriz_habilidades, activos_asignaciones. Las demás tablas (colaboradores, clientes, proyectos, roles…) son catálogos → dimensiones |
| 6. ¿Dónde va el análisis y la visualización? | Al final, en las aplicaciones: dashboard del director, reportes de rutina, consultas específicas, análisis OLAP y minería de datos |

**Conclusión de la Actividad 9 (la idea que más le gusta a la maestra):** el problema de OT no es la falta de dashboards, sino cómo guarda sus datos. Primero arquitectura y limpieza, luego visualización.

---

## 6. Métricas, indicadores y KPIs

**En fácil (coche):** métrica = "recorrí 300 km" · indicador = "rindo 15 km/l" (combina dos métricas) · KPI = "quiero rendir ≥ 15 km/l porque mi objetivo es ahorrar" (indicador clave con meta y objetivo).

| Concepto | Definición | Ejemplo en OT |
|---|---|---|
| Métrica | Dato que se cuenta o calcula directo | Sueldo integrado, número de asignaciones, habilidades por persona, costo por hora |
| Indicador | Combina métricas para evaluar cómo va el negocio | Costo de la banca, % de nómina en proyectos |
| KPI | Indicador **clave**, ligado a un objetivo estratégico y con **meta** | Margen sobre costo con meta de 20 a 30% |
| OKR | Objetivo cualitativo + 3 a 5 resultados clave medibles, por un periodo | "Reducir la banca: bajar a 10 personas antes de marzo" |
| KPI vs. OKR | El KPI monitorea la operación siempre; el OKR empuja un cambio en un periodo | |

**Truco:** ¿el costo por hora es métrica, indicador o KPI? Es una **métrica calculada**. Se vuelve **indicador** cuando lo comparas con la tarifa (para ver si deja margen). No es KPI porque no tiene meta.

### Fórmulas de OT

| Fórmula | Cálculo |
|---|---|
| Costo mensual | Sueldo total integrado × **1.25** (antes 1.20) |
| Costo por hora | Costo mensual ÷ **176** (22 días × 8 h) |
| Horas al mes de una asignación | 176 × % de dedicación (consultor 100%, gerente 25%) |
| Ingreso mensual | Tarifa USD × tipo de cambio (**18.55**) × horas |
| Utilidad | Ingreso − costo |
| **Margen (como lo mide OT)** | **(Ingreso − costo) ÷ costo** |
| Cotización de OT | Semanas × 40 h × tarifa del rol |
| Tarifa mínima para 20% | Costo por hora × 1.20 ÷ tipo de cambio (en USD) |

**Ojo con el margen (números chiquitos):** costo $100, cobro $150 → sobre **costo** = 50/100 = **50%** · sobre **ingreso** = 50/150 = **33%**. Misma ganancia, dos porcentajes.

### Indicadores de consultoría (Act 3.1, página del curso)

| Indicador | Fórmula | Qué detecta |
|---|---|---|
| Tasa de utilización | Horas facturables ÷ horas disponibles | Cuánto del tiempo pagado se cobra |
| Margen de utilidad por proyecto | (Ingresos − costos) ÷ ingresos | Si de verdad ganas con cada proyecto |
| Rotación (attrition) | % de empleados que se van voluntariamente en un periodo | Costo de contratar y capacitar, pérdida de conocimiento |
| NPS del cliente | % promotores (9-10) − % detractores (0-6). Pasivos (7-8) no cuentan | Lealtad del cliente |
| Entregas a tiempo | Proyectos entregados en fecha ÷ totales × 100 | Retrasos, sobrecarga, mala planeación |
| Tasa de propuestas ganadas | Propuestas ganadas ÷ enviadas × 100 | Precio, propuesta de valor, seguimiento comercial |

### Marcos de referencia de KPIs (Actividad 10)

| Marco | Idea |
|---|---|
| Balanced Scorecard (Kaplan y Norton) | 4 perspectivas: financiera, cliente, procesos internos, aprendizaje y crecimiento |
| KPIs de e-commerce | Conversión, ticket promedio, carritos abandonados, etc. |
| Service KPIs | Tiempo de respuesta, resolución, satisfacción |
| Sales Funnel (CRM) | Conversión entre etapas: prospección → requerimiento → cotización → propuesta → negociación → cierre |
| Riendas del negocio (financieras) | Ventas, margen, flujo, rentabilidad |
| Indicadores de consultoría | Los 6 de arriba |
| Indicadores de gestión | Eficiencia y eficacia de procesos |

### Métricas existentes vs. faltantes (Etapa 2)

| Existen hoy | Faltan (no hay campo en la app) |
|---|---|
| 75 activos y 32 bajas | Monto y horas vendidas por proyecto |
| Personal por puesto, departamento, nómina | Horas o % de dedicación por persona |
| Sueldo integrado y nómina total | Tarifa de venta por hora |
| Habilidades por persona y nivel | Ingreso por asignación (horas × tarifa) |
| Asignaciones por consultor y duración | Costo por asignación (horas × costo/hora) |
| Proyectos por cliente y estatus | Fecha de última evaluación de habilidades |

### Los 10 KPIs propuestos a OT y su confiabilidad

| KPI | Confiabilidad |
|---|---|
| % de nómina destinado a proyectos | Confiable |
| Costo de la banca | Confiable |
| Habilidades que dependen de una sola persona | Confiable |
| % de registros en verde | Confiable |
| Colaboradores pendientes de confirmar | Parcial |
| Utilidad por proyecto | Parcial |
| Facturación esperada | Parcial |
| Liberación de colaboradores | Parcial |
| Utilización real del tiempo | No disponible |
| Utilidad real después de la negociación | No disponible |

**Lección:** no basta con proponer indicadores; hay que asegurar que la empresa capture los datos para calcularlos.

### Las 12 preguntas detonadoras y su respuesta

| # | Pregunta | Respuesta (Etapa 5) |
|---|---|---|
| P1 | ¿Cuántos facturables hay y cuánto cuestan por hora? | 52 facturables (36 consultores, 14 inferidos, 2 gerentes). Consultor promedio ≈ $377/h (rango ~$51 a $723) |
| P2 | ¿Qué habilidades dependen de una sola persona? | 5 habilidades en 4 personas (3 en banca). 6 habilidades que nadie domina |
| P3 | ¿Quién está libre con cierta habilidad y nivel? | Ej.: Oracle Fusion Cloud avanzado → 10 personas (6 en banca, 4 por confirmar). Buscador en la app |
| P4 | ¿Cuántos en banca y cuánto cuestan? | 22 en banca → **$1.42 M/mes**. Con los 15 por confirmar → ≈ $2.28 M |
| P5 | ¿Quién se libera en 30, 60, 90 días? | Nadie en 30; 3 el 1 ene 2027 (Marazzi); 4 en más de 90. 24 sin fecha de fin |
| P6 | ¿Qué % de la nómina está en proyectos? | **47.8%** |
| P7 | ¿Alguien pasa del 100% de dedicación? | No (con el supuesto 100% consultor / 25% gerente). Solo un gerente en 2 proyectos |
| P8 | ¿Margen por proyecto? ¿Cuáles < 20%? | Ninguno con gente asignada baja de 20%, ni a 40 USD/h. Más bajo: Asignación indefinida (METALSA), 45% a 40 USD/h. 8 de 12 proyectos sin nadie |
| P9 | ¿Qué clientes/tipos dejan más? | En dinero METALSA ($1.32 M/mes, 67%). En % Allegion (256%). El que más deja no es el más rentable |
| P10 | ¿Top 10 de consultores? | Los 4 primeros en Migración eBs. Como usamos la misma tarifa para todos, el orden sigue al costo (falta tarifa por perfil) |
| P11 | ¿Facturación próxima? | Diciembre ≈ $4.33 M a 45 USD/h ($3.85 M a $4.82 M según tarifa). Enero baja ≈ $331 mil |
| P12 | ¿Qué tan completos están los datos y quién los mantiene? | Verde 20%, amarillo 67%, rojo 13%. No se sabe quién actualiza: la app no registra quién cambia qué y los 6 usuarios son Administrador |

### El cotizador (método de OT)

| Concepto | Ejemplo: 2 consultores Oracle Cloud en banca, 100%, 6 meses |
|---|---|
| Sueldo mensual del equipo | $125 mil |
| Costo administrativo (25%) | $31 mil |
| Costo mensual total | $156 mil |
| + Margen | 25% |
| + Riesgo | 5% |
| + Negociación | 3% (OT usa 2-3%) |
| Precio mensual | $211 mil |
| Precio total | $1.26 M |
| Tarifa promedio | ≈ 32.3 USD/h (debajo de la referencia de 40 → hay espacio para negociar) |

---

## 7. Visualización, dashboards e historias

**Módulo IV.** Lo de esta sección mezcla conceptos generales de visualización con lo que hicimos en la app.

| Concepto | Qué es |
|---|---|
| Reporte | Detalle para consultar, periódico (tablas, listas). Ej.: costo por hora de cada consultor del mes |
| Dashboard (tablero de control) | Vista visual de varios indicadores en una pantalla, interactiva y actualizada, para monitorear |
| Scorecard | Compara indicadores **contra metas** (semáforo). Más estratégico; ej.: Balanced Scorecard |
| Historia de datos (storytelling) | Ordenar las visualizaciones como un relato: contexto → hallazgo → qué hacer |

| Tipo de dashboard | Para quién | En OT |
|---|---|---|
| Estratégico | Dirección: pocos KPIs de alto nivel | Vista **Dirección** |
| Operativo / táctico | Quien opera día a día | Vista **Operación** (quién está libre, cuándo se libera) |
| Analítico | Explorar y profundizar | Buscador de talento, simulador de dedicación |

### Qué gráfica usar

| Quiero mostrar… | Gráfica |
|---|---|
| Comparar categorías | Barras |
| Tendencia en el tiempo | Línea |
| Parte de un todo | Barras apiladas (pastel solo con pocas categorías) |
| Relación entre 2 variables | Dispersión |
| Distribución | Histograma |
| Un número clave | Tarjeta de KPI |
| Fechas de inicio/fin | Línea de tiempo (tipo Gantt) |
| Contra una meta | Barras con una franja o línea de meta (ej.: franja 20-30% de margen) |

### Buenas prácticas

| Práctica | Por qué |
|---|---|
| Lo más importante arriba a la izquierda | Es donde se mira primero |
| Pocos KPIs arriba (la vista Dirección tiene 5) | Demasiados distraen |
| Siempre con contexto (meta, periodo anterior, escenario) | Un número solo no dice si es bueno o malo |
| Color con significado y consistente (rojo = mal) | El color se lee como mensaje |
| Quitar ruido (3D, sombras, adornos) | Que se vea el dato, no el decorado |
| Títulos que digan el hallazgo, no solo el tema | El director entiende el punto en 5 segundos |
| Barras empiezan en cero, unidades en los ejes | Para no exagerar diferencias |
| Diseñar para el usuario (Dirección ≠ Operación) | Cada quien decide cosas distintas |
| Datos limpios antes que gráficas bonitas | Un tablero con datos malos lleva a malas decisiones |

### Nuestra app (Etapa 5, 2a parte)

| Vista | Para quién | Qué muestra |
|---|---|---|
| 1. Dirección | Quien decide sobre el dinero | 5 KPIs (nómina $4.90 M, 47.8% financiada por proyectos, banca $1.42 M, facturación dic $4.33 M, margen asignados 85%), a dónde se va la nómina, efecto del factor 1.20 vs 1.25, margen por proyecto con 3 tarifas y franja de meta, utilidad por cliente y por tipo, facturación a 6 meses, top 10 |
| 2. Operación | Quien asigna gente | Liberación 30/60/90, línea de tiempo de quién se libera, buscador por habilidad y nivel, habilidades de una sola persona, costo por hora vs tarifas, simulador de dedicación |
| 3. Cotizador | Quien cotiza | Elegir colaboradores, % dedicación, duración, margen, riesgo y negociación → precio y tarifa por hora (gráfica de cascada "de sueldo a precio") |
| 4. Calidad y captura | RH / quien captura | Semáforo, campos que más faltan, campos obligatorios propuestos, datos nuevos a capturar, KPIs por confiabilidad |

**La historia:** cada vista termina con "paso X de 4" y un botón al siguiente. Cuánto cuesta la banca → quién está disponible → cuánto cobrar por esa gente → qué datos faltan para decidir mejor. Controles para cambiar factor administrativo, tarifa y tipo de cambio.

---

## 8. Plataformas de BI y Gartner

### Los 4 escenarios del futuro de la analítica y BI (Gartner, Actividad 4, Quiz 3 y 4)

| Escenario | En fácil | Ejemplos | Ventaja | Desafío | En OT sería… |
|---|---|---|---|---|---|
| **Plataformas de BI** | La tienda de siempre, ahora con un asistente de IA dentro | Power BI (Fabric), Tableau, Sisense | Aprovecha infraestructura y gobernanza existentes; transición gradual | Gobernanza y sesgo de automatización si no hay capa semántica ni supervisión | Agente que cada lunes narra la ocupación y sugiere reasignaciones |
| **Plataformas de datos + herramientas semánticas** | Ir a la bodega del fabricante con catálogo oficial | Databricks, Snowflake, Cube | **Gobernanza ALTA**: una sola verdad | **Flexibilidad BAJA**: requiere modelado previo | Tablas en Snowflake con la regla oficial de costo/hora |
| **Aplicaciones de dominio** | La respuesta aparece en la pantalla donde trabajas | SAP Business AI, FICO, Aera | Cero fricción, decisión en un clic | Adopción desigual y silos semánticos | Al crear un proyecto, la app sugiere a quién asignar |
| **Aplicaciones nativas de LLM** | Preguntarle a un amigo que sabe de todo | ChatGPT, Claude, Gemini | **Flexibilidad ALTA**, exploración ad hoc | **Gobernanza BAJA**: alucinaciones, silos | Subir el Excel de staffing y preguntar quién está libre |

| Dato de Gartner | Valor |
|---|---|
| Dashboards reemplazados por narrativas con GenAI para 2028 | 60% |
| Usuarios de autoservicio que usarán LLM para análisis exploratorio para 2028 | 60% |
| Recomendación para LLM | Humano en el ciclo (human-in-the-loop), pilotos de bajo riesgo, monitorear prompts |
| Nuevo rol de los equipos de BI | Dejar de hacer tableros a mano y supervisar/configurar agentes de IA |
| Capa semántica compuesta | Base central de definiciones ("margen", "cliente activo") iguales en toda la empresa; estándar OSI (Open Semantic Interchange) |

### Magic Quadrant de Analytics y BI (Gartner, 29 jun 2026)

| Eje / cuadrante | Qué significa |
|---|---|
| Eje vertical | Capacidad de ejecución (¿lo hace bien hoy?) |
| Eje horizontal | Completitud de visión (¿va hacia donde va el mercado?) |
| Líderes | Ejecutan y tienen visión |
| Retadores | Ejecutan bien, menos visión |
| Visionarios | Buena visión, ejecutan menos |
| Nicho | Enfocados en un segmento |

| Cuadrante 2026 | Plataformas |
|---|---|
| Líderes | Microsoft (Power BI / Fabric), Google (Looker), Salesforce (Tableau), Qlik, ThoughtSpot, AWS (Amazon Quick) |
| Visionarios | Oracle (Analytics Cloud), SAP (Analytics Cloud), IBM (Cognos), Databricks (debut), SAS, Strategy (ex MicroStrategy), ServiceNow (Pyramid), Tellius, GoodData.AI |
| Retadores | Alibaba Cloud (Quick BI), Domo |
| Nicho | Incorta, Sigma, Zoho |

**Tendencia del mercado:** analítica agéntica (agentes de IA), capas semánticas gobernadas y analítica conversacional.

**Magic Quadrant vs. Capacidades Críticas:** el MQ califica al **proveedor** en general; Capacidades Críticas califica al **producto por caso de uso**. Por eso no hay "la mejor" en abstracto.

| Plataforma | Fortaleza (Gartner) | Precaución (Gartner) |
|---|---|---|
| Power BI (Microsoft) | Muy extendido (fácil encontrar talento); integrado con Excel y Teams; Fabric une ingeniería, almacén y BI | Depende de Fabric; workspaces se multiplican → reportes y modelos semánticos duplicados |
| Looker (Google) | Capa semántica **LookML** = una sola verdad; gobernanza fuerte; multinube | Visto como herramienta de desarrolladores; reportes pixel-perfect limitados; más atractivo en Google Cloud |
| Tableau (Salesforce) | Comunidad grande y activa; Tableau Prep para preparación visual | (revisa el comparativo) |
| Qlik | Motor **asociativo** en memoria (explorar sin rutas fijas); despliegue nube/on-premise/híbrido | Sin nube propia; depende de su caché en memoria |
| ThoughtSpot | Analítica conversacional (agente Spotter); se conecta a capas semánticas externas (dbt, LookML) | (revisa el comparativo) |
| Oracle Analytics Cloud | Analítica preconstruida para Fusion (FDI); asistentes de IA por rol | Se usa sobre todo dentro del ecosistema Oracle; poca visibilidad |
| Databricks | Gobernanza con Unity Catalog; Genie convierte lenguaje natural en SQL | Atado a su plataforma; reportes operativos menos maduros |

### "¿Cuál es mejor y por qué?" (viene en el examen)

| Paso | Qué haces |
|---|---|
| 1. Criterios | Ecosistema y fuentes de la empresa, capa semántica/gobernanza, costo de licencias, comunidad y curva de aprendizaje, IA/agentes, despliegue |
| 2. Comparar | 2 o 3 opciones con fortaleza y precaución |
| 3. Elegir con contexto | Amarrarlo a la empresa |

> **Respuesta modelo:** "Depende del caso de uso; por eso Gartner evalúa capacidades críticas y no solo un ranking. Para OT recomendaría **Looker con BigQuery**: es Líder en el Magic Quadrant 2026, su capa semántica LookML asegura que el costo por hora y el margen se calculen igual en todos los reportes, y la app de OT ya vive en Firebase, que es de Google. **Power BI** sería la alternativa si OT estandarizara en Microsoft, aunque depende de Fabric y tiende a duplicar reportes. **Oracle Analytics Cloud** tendría lógica porque OT es Oracle Gold Partner. Nosotros usamos **Python con Dash** porque el equipo tenía Mac y así OT no paga licencias."

### Herramientas del curso

| Herramienta | Para qué |
|---|---|
| Power BI (+ Power Query) | Dashboards; Power Query para manipular consultas tipo SQL (Act 11) |
| Tableau | Dashboards e historias; Tableau Public para publicar |
| Python (pandas, matplotlib, Plotly Express, Dash) | Limpieza, análisis y apps web de dashboards |
| SQL / SQLite | Consultas, integridad, modelo físico |
| Snowflake | Plataforma de datos en la nube (4 cursos de certificación) |
| Microsoft Azure Fundamentals | Certificación de nube |
| Zoho Analytics, SAP Analytics Cloud, Julius AI | Otras plataformas vistas en el Módulo I |

---

## 9. Metadatos e IA

**En fácil:** una foto en tu celular. La foto es el dato; fecha, ubicación y cámara son los **metadatos**. Sin ellos no podrías buscar "fotos de Monterrey de diciembre".

| Tipo de metadato | Qué es | En OT |
|---|---|---|
| Técnico | Diccionario de datos, esquema, tipos, **linaje** (de dónde viene y a dónde va) | `metadata_tabla_acondicionada.csv` |
| De negocio | Definición de KPIs, dueño del dato, regla de cálculo | Qué es exactamente "banca" o "margen" |
| Catálogo de datos | Herramientas para buscar, auditar y entender los datos | |

### Relación bidireccional (Quiz 7)

| Metadatos → ayudan a la IA | IA → ayuda a los metadatos |
|---|---|
| **Contexto y significado**: entiende propósito y relaciones | **Automatización masiva**: etiqueta y resume miles de registros |
| **Búsqueda y recuperación** más precisa | **Extracción semántica**: detecta entidades y habilidades ocultas en textos |
| **Gobernanza y trazabilidad**: permisos, origen, explicar resultados | **Limpieza y estandarización**: detecta inconsistencias y rellena faltantes |

| Desafío | Por qué |
|---|---|
| Calidad y sesgos | Metadatos malos → la IA decide mal (basura entra, basura sale) |
| Privacidad y seguridad | Los metadatos revelan fechas, ubicaciones, accesos, sueldos |

### 4 casos de uso en una consultora

| Caso | Papel de los metadatos | Papel de la IA |
|---|---|---|
| Staffing inteligente | Nivel, habilidad, idioma, disponibilidad, ubicación | Cruza requisitos del cliente y sugiere candidatos en segundos |
| Extracción de habilidades | Se actualiza el perfil automáticamente | Lee entregables y detecta competencias nuevas |
| Seguridad y control de acceso | Etiquetas de confidencialidad y roles autorizados | Filtra respuestas del chat interno según quién pregunta (no filtrar sueldos) |
| Prevención de rotación | Horas extra, último ascenso, encuestas de clima | Detecta riesgo de burnout o renuncia y sugiere rotaciones o capacitación |

| Antes vs. después | Sin metadatos | Con metadatos + IA |
|---|---|---|
| Búsqueda de perfiles | Lenta, palabras exactas en PDFs viejos | Recomendación instantánea por habilidad, costo y disponibilidad |
| Privacidad | Riesgo de filtrar sueldos en el chat | Respuestas filtradas según el rol |
| Actualizar CV | Formularios manuales | Etiquetado automático con los entregables |

### Esquema de metadatos de un empleado

| Categoría | Campo | Ejemplo | Uso en IA |
|---|---|---|---|
| Identificación | id_empleado | EMP-2048 | Ligar sistemas sin duplicar |
| Identificación | nivel_jerarquico | Senior Consultant | Filtrar por seniority y tarifa |
| Identificación | ubicacion_base | Monterrey | Logística |
| Competencias | habilidades_tecnicas | Python, SQL, Power BI | Emparejar con el proyecto |
| Competencias | industrias_experiencia | Banca, Retail | Contexto sectorial |
| Competencias | idiomas_certificados | Inglés C1 | Cuentas internacionales |
| Disponibilidad | porcentaje_asignacion | 20% (80% libre) | Capacidad inmediata |
| Disponibilidad | fecha_liberacion | 2026-12-15 | Planear proyectos |
| Desempeño | calificacion_desempeno | 4.7 | Ponderar calidad |
| Desempeño | horas_extra_trimestre | 42 | Alerta de burnout |
| Seguridad | nivel_confidencialidad | Restringido / RRHH | Bloquear datos sensibles |
| Seguridad | roles_autorizados | Socio, HR_Manager | Quién ve qué |

---

## 10. Tipos de analítica y tendencias

### Tipos de analítica (Módulo V)

| Tipo | Pregunta (como el doctor) | En OT |
|---|---|---|
| Descriptiva | ¿Qué pasó? (qué tienes) | La banca cuesta $1.42 M al mes |
| Diagnóstica | ¿Por qué pasó? | 24 de 31 asignaciones sin fecha de fin → no se planea |
| Predictiva | ¿Qué va a pasar? | Enero baja la facturación porque terminan 3 asignaciones; pronosticar la banca con la historia semanal |
| Prescriptiva | ¿Qué hacer? | Asigna a estos 2 consultores de la banca al proyecto nuevo |
| Cognitiva | IA que imita el razonamiento humano | Asistente que entiende preguntas en lenguaje natural |
| Minería de datos | Encontrar patrones en datos históricos | Patrones de quién cae en banca |

**Dónde llegamos:** sobre todo **descriptiva**. La predictiva es el siguiente paso cuando el ETL semanal acumule historia.

### Las 10 tendencias de Gartner (PDF Tendencias)

**3 directrices:** acelerar el cambio · operacionalizar el valor comercial · todo distribuido.

| # | Tendencia | En una línea |
|---|---|---|
| 1 | IA más inteligente, responsable y escalable | Funciona con menos datos ("datos pequeños"), cuida privacidad y sesgo |
| 2 | Datos y análisis componibles | Armar soluciones como Lego; low-code / no-code; nube |
| 3 | Data fabric (tejido de datos) | Integra y vigila los datos automáticamente: −30% integración, −30% despliegue, −70% mantenimiento |
| 4 | De datos grandes a pequeños y amplios (small & wide data) | Menos datos pero de más fuentes |
| 5 | XOps | DataOps, MLOps, ModelOps y PlatformOps con prácticas de DevOps |
| 6 | Inteligencia de decisiones diseñada | Diseñar cómo se toman decisiones, no solo reportes |
| 7 | Datos y análisis como función central | Si el CDO participa en la estrategia, el valor sube 2.6× |
| 8 | Los gráficos (grafos) lo relacionan todo | Redes de relaciones; ~50% de consultas de IA a Gartner involucran grafos |
| 9 | Auge del consumidor aumentado | En vez de dashboards fijos, insights automáticos y conversacionales que te llegan |
| 10 | Datos y análisis en el borde (edge) | Analizar donde se generan los datos, menos latencia |

---

## 11. Números clave

**Los 5 que tienes que decir sí o sí:** 22 en banca · $1.42 M al mes · 47.8% de la nómina en proyectos · 24 de 31 asignaciones sin fecha de fin · 20% de registros en verde.

Cifras de dinero con factor 1.25 y 45 USD/h, salvo que diga otra cosa.

| Tema | Dato | Valor |
|---|---|---|
| Datos | Corte de extracción | 16 nov 2026 (9 colecciones → 11 CSV) |
| Datos | Colaboradores | 107 (75 activos, 32 bajas) |
| Datos | Registros de habilidades | 1,539 (1,276 en la tabla puente tras limpiar) |
| Datos | Asignaciones / proyectos / clientes / habilidades del catálogo | 31 / 12 / 8 / 71 |
| Datos | Tabla acondicionada | 76 × 51 |
| Personas | Facturables | 52 (36 consultores, 14 inferidos, 2 gerentes) |
| Personas | Estado | 30 asignados · 22 en banca · 15 por confirmar · 8 no facturables |
| Banca | Costo | **$1.42 M/mes** (con 1.20 era $1.36 M; diferencia ≈ $57 mil/mes, $682 mil/año) |
| Banca | Con los 15 por confirmar | ≈ $2.28 M/mes |
| Nómina | Total mensual | $4.90 M |
| Nómina | % en proyectos | **47.8%** |
| Nómina | Reparto | 49% asignados ($2.41 M) · 29% banca ($1.42 M) · 18% por confirmar ($864 mil) · 4% no facturable ($209 mil) |
| Margen | Proyectos con gente | 4 de 12; todos > 20% aun a 40 USD/h |
| Margen | Más bajo | Asignación indefinida (METALSA): 45% a 40 USD/h; 18 personas, ≈ $1.55 M/mes de costo |
| Margen | De lo asignado | 85% a 45 USD/h · 64% a 40 USD/h |
| Clientes | Utilidad mensual | METALSA $1.32 M (67%) · Allegion $528 mil (256%) · Daltile $147 mil (80%) |
| Tipo de proyecto | Utilidad / margen | Asignación de recursos $980 mil (63%) · Implementaciones $675 mil (173%) · Pólizas $336 mil (84%) |
| Facturación | Diciembre 2026 | $4.33 M (rango $3.85 M a $4.82 M) |
| Facturación | Enero 2027 | Baja ≈ $331 mil (terminan 3 de Marazzi) |
| Liberación | Próximos 30 días | Nadie; 3 entre 31-60 días (1 ene 2027); 4 en > 90 días |
| Liberación | Sin fecha de fin | 24 de 31 (18 indefinidas, 6 sin capturar) ≈ 77% |
| Talento | Habilidades de una sola persona | 5 habilidades, 4 personas (3 en banca) |
| Talento | Que nadie domina | 6 (OPM, Taleo, OBI, FUSE, empatía, resolución de conflictos) |
| Talento | Habilidades avanzadas promedio | En banca 8.1 · asignados 4.2 · por confirmar 6.0 (10 de 22 en banca sin habilidades registradas) |
| Costos | Costo promedio/hora consultor | ≈ $377 MXN |
| Costos | Tarifas en pesos (TC 18.55) | 40 USD = $742 · 45 = $835 · 50 = $928 |
| Costos | Pierden dinero a 40 USD/h | 4 colaboradores cuestan > $742/h |
| Dedicación | Capacidad pagada no facturada | $2.35 M/mes (≈ 48%); al 80% → $2.80 M; cada 10 puntos ≈ $228 mil/mes |
| Calidad | Semáforo | 20% verde · 67% amarillo · 13% rojo |
| Calidad | Campos que más faltan | Puesto 29 · rol 29 · habilidades 28 · fecha de inicio 21 |
| Modelo | Tablas del modelo físico (estrella) | 9 (1 hecho, 7 dimensiones, 1 puente) |
| Modelo | Hechos en el modelo lógico (constelación propuesta) | 4 |

---

## 12. Trampas

| # | Trampa | Cómo contestarla |
|---|---|---|
| 1 | **Margen sobre costo vs. sobre ingreso** | El equipo usa (ingreso − costo) ÷ costo porque así lo mide OT. La lámina de clase usa ÷ ingreso. Di cuál usas y por qué. Por eso Allegion sale en 256% (sobre ingreso nunca pasaría de 100%) |
| 2 | **Factor 1.20 vs. 1.25** | Etapas 2, 3, 5 (1a parte), Act 9 y Evidencia 1 usan 1.20. Desde la reunión del 25 nov es 1.25. Banca: $1.36 M vs $1.42 M. Di con qué factor |
| 3 | **"La banca se come el X% de la utilidad"** | Evidencia 1: 85% (a 40 USD/h, factor 1.20). Documento Etapa 5: ≈ 65% (a 45 USD/h). Cada uno en su escenario |
| 4 | **45 sin asignación ≠ 45 en banca** | Incluía administrativos y asignaciones sin capturar. Banca real: 22 facturables + 15 por confirmar |
| 5 | **Márgenes sospechosos** | Allegion 256% y un consultor con 738% salen por costos/hora muy bajos (≈ $100). Decir: "hay que validar el sueldo capturado" |
| 6 | **Top 10 de consultores** | Misma tarifa para todos → el ranking solo refleja quién cuesta menos |
| 7 | **¿Cuál grano?** | Tabla acondicionada y `fact_asignacion` implementado: colaborador activo en una asignación a la fecha de corte. Fact_Asignacion del modelo lógico: colaborador × proyecto × mes. Fact_CostoColaborador (propuesto): colaborador × mes. Di de qué tabla y si es lo implementado o lo propuesto |
| 16 | **¿Estrella o constelación?** | Las dos, en momentos distintos: **constelación** = diseño lógico propuesto (Etapa 4); **estrella** = modelo físico implementado (Etapa 5): 1 hecho, 7 dimensiones, 1 puente |
| 17 | **47.8% vs. 49%** | 47.8% = costo de asignación ponderado por dedicación ÷ nómina total (el gerente cuenta 25% por proyecto). 49% = costo completo de las 30 personas con estado "Asignado" ÷ nómina. El factor 1.20 o 1.25 no cambia el 47.8% porque se cancela arriba y abajo |
| 18 | **¿Implementaron SCD tipo 2?** | No. Se propuso en el lógico; el físico es una sola foto al 16 nov 2026, así que todavía no hay historia que versionar |
| 8 | **Dedicación estimada** | "Nadie pasa del 100%" solo con el supuesto 100% consultor / 25% gerente; la app no guarda horas |
| 9 | **Datos de prueba** | Era un sandbox (todos se apellidan Pérez). Lo valioso es la estructura y las brechas, no las cifras exactas |
| 10 | **INNER JOIN** | Tira renglones sin pareja → por eso "Sin asignación"/"Sin cliente" (llave 0) y "Sin fecha" (−1). Hecho y vista tienen los mismos 76 registros |
| 11 | **Seguridad** | Firebase Hosting es público: con sueldos reales el JSON va en Firestore con reglas de solo administradores. Cuenta del ETL de solo lectura |
| 12 | **Balanced Scorecard** | Canvas dice "Kaplan & Kaplan"; los autores son **Kaplan y Norton** |
| 13 | **Dashboards vs. datos** | El problema de OT no es la falta de tableros sino cómo guarda los datos. Primero limpieza y arquitectura |
| 14 | **Costo por hora ¿métrica o indicador?** | Métrica calculada; indicador cuando se compara con la tarifa; no es KPI (no tiene meta) |
| 15 | **Gobernanza vs. flexibilidad** | Más gobernanza + menos flexibilidad = plataformas de datos con capa semántica. Lo opuesto = LLM nativas |
