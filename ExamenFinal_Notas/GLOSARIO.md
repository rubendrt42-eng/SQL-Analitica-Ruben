# Glosario · Examen final

Cada término en una línea, con su ejemplo en OT cuando aplica. Busca con Ctrl + F.

| Término | Qué es | Ejemplo en OT |
|---|---|---|
| Alucinación | Cuando un modelo de IA inventa una respuesta que suena segura pero es falsa | Riesgo de subir el Excel de staffing a ChatGPT |
| Análisis de brechas | Comparar lo que se puede calcular hoy contra lo que se necesita | La app sabe el costo pero no el ingreso |
| Analítica cognitiva | IA que imita el razonamiento humano | Asistente que entiende preguntas en lenguaje natural |
| Analítica descriptiva | ¿Qué pasó? | La banca cuesta $1.42 M al mes |
| Analítica diagnóstica | ¿Por qué pasó? | 24 de 31 asignaciones sin fecha de fin |
| Analítica predictiva | ¿Qué va a pasar? | Pronosticar banca y facturación |
| Analítica prescriptiva | ¿Qué hacer? | Sugerir a quién asignar |
| Analítica agéntica | Agentes de IA que hacen tareas del análisis (preparar, analizar, narrar) | Tendencia del MQ 2026 |
| Atributo | Dato descriptivo (no numérico de negocio) | Ciudad, puesto, nivel |
| Balanced Scorecard | Marco de KPIs con 4 perspectivas: financiera, cliente, procesos, aprendizaje | Kaplan y Norton |
| Banca | Consultor facturable sin proyecto: cuesta y no factura | 22 personas |
| Bitácora de limpieza | Registro de cada arreglo hecho a los datos | `bitacora_limpieza.csv` |
| Business Intelligence (BI) | Convertir datos en información para decidir | El tablero para el director |
| Capa semántica | Definiciones oficiales de métricas iguales en toda la empresa | Costo/hora = sueldo × 1.25 ÷ 176 |
| Catálogo de datos | Herramienta para buscar, auditar y entender los datos | |
| Constelación | Varios hechos que comparten dimensiones | 4 hechos en el modelo lógico propuesto (no implementado) |
| CRISP-DM | Metodología de 6 fases para proyectos de datos | Negocio, datos, preparación, modelado, evaluación, despliegue |
| CRM | Sistema de ventas y clientes | Donde OT tiene tarifas y oportunidades (fase 2) |
| Dashboard | Tablero visual con varios indicadores para monitorear | Vista Dirección |
| Data fabric | Capa que integra y vigila los datos automáticamente | Tendencia 3 |
| Data lake | Repositorio de datos crudos, estructurados y no estructurados | |
| Data mart | Parte del almacén para un área | People, Operación, CRM_Clientes |
| Data warehouse (DWH) | Almacén central con datos limpios e históricos | BigQuery propuesto |
| Dimensión | Tabla de contexto (quién, qué, cuándo, dónde) | Dim_Colaborador |
| Dimensión conformada | Dimensión compartida por varios hechos | Colaborador, Tiempo |
| Dimensión degenerada | ID que vive en el hecho sin tabla propia | id_oportunidad_crm |
| Edge (borde) | Analizar los datos donde se generan | Tendencia 10 |
| ETL / ELT | Extraer, transformar, cargar (ELT: carga y luego transforma) | Script de Python cada lunes |
| Factor administrativo | Lo que se suma al sueldo por impuestos, prestaciones y oficina | 1.25 (antes 1.20) |
| Facturable | Colaborador cuyo trabajo se cobra al cliente | 52 personas |
| Firebase / Firestore | Plataforma de Google; Firestore es su base NoSQL | Donde vive la app de OT |
| Grano | Qué representa un renglón de la tabla de hechos | Lógico: colaborador × proyecto × mes · Físico: colaborador activo en una asignación al 16 nov 2026 |
| Human-in-the-loop | Un humano revisa lo que hace la IA | Validar la lista antes de asignar |
| Indicador | Combina métricas para evaluar el negocio | % de nómina en proyectos |
| INNER JOIN | Une solo registros con pareja en ambas tablas | Hecho con dimensiones |
| Integridad referencial | Que cada llave foránea apunte a un registro que existe | Prueba de la Etapa 5 |
| Kimball | Metodología de modelado dimensional (hechos + dimensiones) | |
| KPI | Indicador clave con meta, ligado a la estrategia | Margen 20-30% sobre costo |
| LEFT JOIN ... IS NULL | Consulta para encontrar registros huérfanos | Etapa 2 |
| Linaje (lineage) | De dónde viene y a dónde va un dato | Metadato técnico |
| Llave foránea (FK) | Columna que apunta a la llave de otra tabla | sk_colaborador en el hecho |
| Llave natural (NK) | ID que trae el sistema origen | id_otc |
| Llave primaria (PK) | Identifica cada registro de una tabla | |
| Llave sustituta (SK) | ID interno creado en el almacén | sk_colaborador |
| LookML | Lenguaje de la capa semántica de Looker | |
| Magic Quadrant | Gráfica de Gartner: ejecución × visión; Líderes, Retadores, Visionarios, Nicho | MQ 2026 |
| Margen (OT) | (Ingreso − costo) ÷ costo | Meta 20-30% |
| Matriz bus | Tabla hechos × dimensiones | Etapa 4 |
| Metadatos | Datos sobre los datos | Técnicos, de negocio, catálogo |
| Métrica | Dato que se cuenta o calcula directo | Sueldo integrado |
| Minería de datos | Encontrar patrones en datos históricos | |
| Modelo físico | El modelo construido en una base: tipos, llaves, restricciones | `modelo_fisico.sql` |
| Modelo lógico | El plano del modelo (tablas y relaciones) | Diagrama de la Etapa 4 |
| Modelo semántico | Capa con reglas de negocio y cálculos (tipo DAX) | Costo por hora |
| Normalización | Organizar tablas para no repetir datos | Modelo relacional sugerido |
| NoSQL | Base de datos sin tablas relacionales fijas (documentos) | Firestore |
| NPS | % promotores − % detractores | Indicador de consultoría |
| Objeto de estudio | Lo que se analiza | Costo de la nómina asignada a proyectos |
| OKR | Objetivo + resultados clave medibles por periodo | |
| OLAP | Procesamiento analítico (consultar y sumar mucho) | Almacén con la estrella |
| OLTP | Procesamiento transaccional (capturar uno a uno) | La app de OT |
| PENDIENTE | Valor de relleno en la app; se trata como vacío | 29 asignaciones |
| Pregunta detonadora | Pregunta de negocio que los datos deben responder | 12 preguntas |
| Regla de negocio | Acuerdo de cómo tratar o calcular los datos | Ligar por código, no por nombre |
| Role-playing | Una dimensión con varios papeles | Dim_Tiempo |
| Rotación (attrition) | % de gente que se va voluntariamente | |
| SCD tipo 1 | Sobrescribir el cambio (sin historia) | |
| SCD tipo 2 | Agregar renglón nuevo con fechas (con historia) | Propuesto en Dim_Colaborador; no implementado |
| Scorecard | Tablero que compara indicadores contra metas | |
| Semáforo de calidad | Verde ≥ 80%, amarillo 50-79%, rojo < 50% de campos clave | 20% / 67% / 13% |
| Small y wide data | Pocos datos pero de muchas fuentes | Tendencia 4 |
| Snowflake (plataforma) | Plataforma de datos en la nube | Certificación del curso |
| Copo de nieve | Modelo con dimensiones separadas en sub-tablas | No lo usamos |
| Esquema estrella | Hecho al centro, dimensiones alrededor | Modelo físico implementado: fact_asignacion + 7 dimensiones + puente |
| Storytelling | Contar los datos como historia: contexto, hallazgo, acción | Las 4 vistas en orden |
| Tabla acondicionada | Tabla limpia lista para analizar | 76 × 51 |
| Tabla de hechos | Números del negocio + llaves | Fact_Asignacion |
| Tabla puente | Resuelve muchos a muchos | puente_colaborador_habilidad |
| Tasa de utilización | Horas facturables ÷ disponibles | |
| XOps | DataOps, MLOps, ModelOps, PlatformOps | Tendencia 5 |
