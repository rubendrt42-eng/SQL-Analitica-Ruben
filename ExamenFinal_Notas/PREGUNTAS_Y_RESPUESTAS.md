# Preguntas y respuestas · Examen final

Una buena respuesta abierta tiene 3 partes: **concepto + lo que hicimos en OT + un número**.

| Sección | Saltar a |
|---|---|
| Preguntas abiertas con respuesta modelo | [Ir](#preguntas-abiertas) |
| Preguntas por etapa del reto | [Ir](#preguntas-por-etapa-del-reto) |
| Preguntas cerradas de práctica | [Ir](#preguntas-cerradas) |

---

## Preguntas abiertas

| # | Pregunta | Respuesta modelo |
|---|---|---|
| 1 | ¿Cuál era el objetivo del reto y la problemática de OT? | Usar BI y analítica para que el director de OT viera en un solo lugar qué consultores tiene, cuánto cuestan, dónde están asignados y cuánto deja cada proyecto. OT vende talento: la gente es casi el 99% de su costo, así que cada consultor en banca es nómina pagada sin facturar. Además, los clientes pagan hasta 120 días después, las tarifas bajaron a 40-50 USD/h y la información estaba en Excel y en una app incompleta. |
| 2 | ¿Cuál fue el objeto de estudio, el hecho y el grano? ¿Por qué ese grano? | Objeto de estudio: el costo de la nómina y qué parte está asignada a proyectos que se cobran. Hecho: la asignación de un colaborador a un proyecto. Grano: en el diseño lógico, un colaborador en un proyecto en un mes (para ver la evolución mensual); en el físico implementado, un colaborador activo en una asignación a la fecha de corte (16 nov 2026), porque solo teníamos una foto de los datos. |
| 3 | ¿Qué problemas encontraron en los datos y cómo los trataron? | 21 de 31 asignaciones con fecha de relleno 1990-01-01, 29 de 31 con rol PENDIENTE, 24 sin fecha de fin, proyectos sin código ligados por nombre y ningún dato de monto, horas o tarifa. Cada problema quedó corregido, eliminado, estimado con una regla de OT o marcado para que OT lo capture. No inventamos el dinero: usamos escenarios de 40, 45 y 50 USD/h. |
| 4 | ¿Qué reglas de negocio definieron? | De OT: costo por hora = sueldo integrado × 1.25 ÷ 176; cotización = semanas × 40 h × tarifa; margen meta 20-30% sobre costo; consultor al 100% en un proyecto y gerente al 25% en 3 o 4. De datos: fecha antes del 2000 = vacía, PENDIENTE no es un valor, costo en 0 = faltante, relacionar por código y no por nombre, las bajas no cuentan en nómina ni banca. |
| 5 | ¿Diferencia entre métrica, indicador y KPI? Ejemplos | Métrica: dato que se calcula directo (sueldo integrado). Indicador: combina métricas para evaluar (costo de la banca $1.42 M/mes, % de nómina en proyectos 47.8%). KPI: indicador clave con meta y ligado a la estrategia (margen 20-30% sobre costo). |
| 6 | ¿Por qué un modelo dimensional y no analizar las tablas de la app? | La app es transaccional (OLTP, NoSQL), hecha para capturar, con datos anidados y relaciones por nombre. El modelo dimensional separa hechos (números) de dimensiones (contexto) para consultar rápido desde cualquier perspectiva. Lo validamos: ninguna llave foránea rota y, al unir las 9 tablas, sale la tabla acondicionada completa de 76 × 51. |
| 7 | ¿Diseñaron una estrella o una constelación? | Las dos, en momentos distintos. En el lógico propusimos una constelación de 4 hechos (asignaciones, costo mensual, habilidades y proyectos vendidos) porque cada proceso tiene su grano y así no se duplica el costo de alguien con 2 proyectos. En el físico implementamos una estrella: `fact_asignacion` con 7 dimensiones y una tabla puente para habilidades; el doble conteo lo evitamos con `cuenta_persona` y `dedicacion`. Los otros hechos quedaron para cuando OT tenga historia y CRM. |
| 8 | ¿Qué hace replicable su solución? | Un ETL automatizado: un script lee Firebase con una cuenta de solo lectura, corre la misma limpieza del notebook, arma la estrella y genera los datos del tablero, cada lunes. Valida totales contra la app antes de cargar; si no cuadran, no carga y avisa. Guarda bitácora y fecha de carga para tener historia. |
| 9 | ¿Cuál es el hallazgo principal y qué recomiendan? | El problema no es la tarifa sino la asignación y la captura de datos: 22 personas en banca cuestan $1.42 M al mes (29% de la nómina), mientras todos los proyectos asignados superan la meta de margen. Recomendaciones: buscar en la banca antes de contratar, definir a los 15 por confirmar, hacer obligatorios rol, puesto, fechas y habilidades, registrar horas y dedicación, y traer del CRM la tarifa de venta. |
| 10 | ¿Qué plataforma de BI recomendarías y por qué? | Depende del caso de uso (Gartner evalúa capacidades críticas). Para OT: Looker con BigQuery, Líder en el MQ 2026; su capa semántica LookML hace que el costo por hora se calcule igual en todo, y la app de OT ya vive en Firebase (Google). Alternativa: Power BI si estandarizan en Microsoft. Usamos Python/Dash porque el equipo tenía Mac y no requiere licencias. |
| 11 | ¿Cómo aplicarías analítica predictiva o IA en OT? | Predictiva: con las cargas semanales se acumula historia para pronosticar banca y facturación. Prescriptiva o de dominio: que al dar de alta un proyecto la app sugiera a quién asignar por habilidad, costo y disponibilidad. Con metadatos (habilidades, % asignación, fecha de liberación) un asistente de IA haría staffing, con control de acceso para no exponer sueldos. |
| 12 | ¿Qué dificultades tuvieron y cómo se vuelven oportunidades? | La app no guarda monto, horas ni tarifa, así que no se podía medir el margen real. Se volvió un análisis de brechas con los campos que OT debe capturar y escenarios que muestran cuánto cambia el resultado. El equipo usa Mac y no podía usar Power BI Desktop, lo que llevó a una app web que OT instala sin licencias. |
| 13 | ¿Qué es el ETL y por qué es importante? | Extraer, transformar y cargar: lleva los datos de la fuente al almacén limpios y con las mismas reglas cada vez. Es importante porque sin limpiar, el tablero diría "45 sin asignación" cuando la banca real eran 22 (había administrativos mezclados), y el director decidiría mal. |
| 14 | ¿Qué son los metadatos y cómo se relacionan con la IA? | Datos sobre los datos (técnicos, de negocio, catálogo). La relación es bidireccional: los metadatos dan contexto, búsqueda y gobernanza a la IA; la IA etiqueta, extrae y limpia metadatos. Riesgos: calidad/sesgos y privacidad. En OT: staffing inteligente con habilidades, % de asignación y fecha de liberación. |
| 15 | ¿Cuáles son los 4 escenarios de Gartner y cuál conviene a OT? | Plataformas de BI con agentes, plataformas de datos con capa semántica (más gobernanza), aplicaciones de dominio (recomendación dentro del sistema) y LLM nativas (más flexibilidad, menos gobernanza). A OT le conviene empezar con una capa semántica gobernada (definiciones únicas de costo y margen) y después llevar recomendaciones a su propia app (dominio). |
| 16 | ¿Cómo armaron la historia de datos? | La app se lee en 4 pasos: Dirección (cuánto cuesta la banca y cuánto dejan los proyectos) → Operación (quién está libre y qué sabe) → Cotizador (cuánto cobrar por esa gente) → Calidad y captura (qué datos faltan). Cada vista termina con "paso X de 4" y un botón al siguiente. |
| 17 | ¿Qué aprendiste / por qué importa este reto en tu carrera (ITD)? | Que la analítica empieza en los datos y no en el dashboard: el 80% del trabajo fue entender el negocio, limpiar y modelar. Usé Python, SQL, Kimball, CRISP-DM, Firebase, Dash, Snowflake y Azure; son las herramientas de un ingeniero en Transformación Digital de Negocios para convertir datos en decisiones. |

---

## Preguntas por etapa del reto

Así fueron los Quiz 1, 5 y 6 (uno por etapa).

| Etapa | Pregunta probable | Respuesta corta |
|---|---|---|
| 1 | ¿Qué información se obtuvo en la entrevista con el socio? | Historia y modelo de negocio de OT, cómo cotizan, cómo calculan el costo de un consultor, de dónde salen los datos (Excel → app en Firebase), herramienta actual (dashboard básico), recursos tecnológicos, necesidades del director y beneficios |
| 1 | ¿Quién es el usuario y cómo sabrán que aceptó la solución? | El director general (RH mantiene los datos). Criterios de aceptación: ver todo en una pantalla, elegir una fecha y ver quién se libera, % de nómina asignada, margen por proyecto |
| 2 | ¿Qué es el objeto de estudio? | El costo de la nómina y qué parte está asignada a proyectos que se cobran |
| 2 | ¿Qué es una pregunta detonadora? Da 2 | Pregunta de negocio que los datos deben responder: "¿cuánto cuesta la banca?", "¿quién se libera en 30, 60, 90 días?" |
| 2 | ¿Qué es la metadata de la fuente? | La ficha de cada tabla y columna: tipo, llaves (PK/FK), métricas y atributos |
| 2 | ¿Qué atributos adicionales propusiste? | Código, tipo, monto y horas del proyecto; horas/% dedicación y tarifa de la asignación; tarifa estándar del rol; es_facturable; fecha de evaluación de habilidades; días de crédito |
| 3 | ¿Qué métodos de corrección usaron? | 4 resultados: corregido, eliminado, estimado (regla de OT), marcado (solo OT lo captura) |
| 3 | ¿Qué es la tabla acondicionada? | La tabla limpia lista para analizar: 76 renglones × 51 columnas, con columnas calculadas y semáforo de calidad |
| 3 | ¿Qué fórmulas agregaron? | Costo mensual (× 1.25), costo por hora (÷ 176), tarifa mínima 20/30%, ingreso y margen en 3 escenarios, estado de banca, puntaje y semáforo |
| 4 | ¿Pasos de Kimball? | Proceso → grano → dimensiones → hechos |
| 4 | ¿Cuál es la tabla de hechos y sus dimensiones? | Fact_Asignacion; dimensiones Colaborador, Proyecto, Cliente, Tiempo, Rol |
| 5 | ¿Qué tablas conectaron y cómo? | 9 tablas del modelo (1 hecho, 7 dimensiones, 1 puente) en SQLite; INNER JOIN con llaves sustitutas, muchos a uno, con registros "Sin…" para no perder filas |
| 5 | ¿Qué métricas venían de la fuente y cuáles calcularon? | Fuente: sueldo integrado, fechas, nivel de habilidad. Calculadas: costo mensual, costo/hora, horas, ingreso, margen, utilidad |
| 5 | ¿Por qué Python y no Power BI/Tableau? | Macs en el equipo y Tableau Public no conecta directo a la base; una app web corre desde un enlace y no requiere licencias |

---

## Preguntas cerradas

| # | Pregunta | Respuesta | Por qué |
|---|---|---|---|
| 1 | Orden de los pasos de Kimball | Proceso, grano, dimensiones, hechos | El grano define qué es un renglón |
| 2 | Grano de Fact_Asignacion | Lógico: colaborador × proyecto × mes · Físico: colaborador activo en una asignación al 16 nov 2026 | Di cuál |
| 3 | ID que se queda en el hecho sin tabla propia | Dimensión degenerada | id_oportunidad_crm |
| 4 | Dimensión usada como fecha de inicio, fin y corte | Role-playing | Dim_Tiempo |
| 5 | Guardar el puesto anterior cuando alguien cambia | SCD tipo 2 | vigente_desde / vigente_hasta (propuesto, no implementado) |
| 6 | Resolver muchos a muchos colaborador-habilidad | Tabla puente | 1,276 registros |
| 7 | Misma dimensión compartida por varios hechos | Dimensión conformada | Colaborador y Tiempo |
| 8 | Varias tablas de hechos que comparten dimensiones | Constelación | 4 hechos en el lógico; el físico es estrella |
| 9 | Costo por hora de OT | Sueldo integrado × 1.25 ÷ 176 | 176 = 22 días × 8 h |
| 10 | Cómo mide OT el margen | (Ingreso − costo) ÷ costo | Meta 20-30% |
| 11 | Escenario Gartner con más gobernanza y menos flexibilidad | Plataformas de datos + capa semántica | Snowflake, Databricks |
| 12 | Escenario con más flexibilidad y menos gobernanza | LLM nativas | Riesgo: alucinaciones |
| 13 | Fase CRISP-DM donde se limpian los datos | Data Preparation | Etapa 3 |
| 14 | Fase CRISP-DM donde se exploran los datos | Data Understanding | Etapa 2 |
| 15 | Fase que la Evidencia 2 pide enfatizar | Deployment | "Vender" la solución |
| 16 | Ejemplo de indicador (no métrica) | % de nómina asignada a proyectos | Combina métricas |
| 17 | Fortaleza distintiva de Looker | Capa semántica LookML | Una sola verdad |
| 18 | Fortaleza distintiva de Qlik | Motor asociativo en memoria | |
| 19 | Fortaleza de Power BI | Muy extendido, integrado con Excel/Teams, Fabric | |
| 20 | Dónde van los modelos normalizados | Sistemas operacionales y área de preparación del ETL | OLTP |
| 21 | Dónde va el modelo multidimensional | Data warehouse y data marts | OLAP |
| 22 | XOps incluye | DataOps, MLOps, ModelOps, PlatformOps | DevOps aplicado a datos |
| 23 | Data fabric reduce | Integración −30%, despliegue −30%, mantenimiento −70% | |
| 24 | NPS | % promotores (9-10) − % detractores (0-6) | Pasivos no cuentan |
| 25 | Tasa de utilización | Horas facturables ÷ horas disponibles | |
| 26 | Balanced Scorecard: perspectivas | Financiera, cliente, procesos internos, aprendizaje y crecimiento | Kaplan y Norton |
| 27 | Tipo de analítica "¿qué va a pasar?" | Predictiva | |
| 28 | Tipo de analítica "¿qué debo hacer?" | Prescriptiva | |
| 29 | Ejes del Magic Quadrant | Capacidad de ejecución y completitud de visión | |
| 30 | Líderes del MQ 2026 | Microsoft, Google, Salesforce (Tableau), Qlik, ThoughtSpot, AWS | |
| 31 | Unión hecho-dimensiones en la app | INNER JOIN con llaves sustitutas | Muchos a uno |
| 32 | Base de datos de la app de OT | Firebase (Firestore, NoSQL) | |
| 33 | % de dashboards que la GenAI reemplazará en 2028 | 60% | Gartner |
| 34 | Metadatos técnicos | Tipos, esquema, linaje | |
| 35 | Metadatos de negocio | Definición de KPIs, dueño del dato, regla de cálculo | |
