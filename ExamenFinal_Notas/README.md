# Examen final · Notas de apoyo

**Rubén David Rodríguez Treviño** (A01198984) · Soporte analítico para la toma de decisiones (TI2006B, Gpo 301) · Reto OT Consulting México

| Archivo | Qué tiene |
|---|---|
| [NOTAS_COMPLETAS.md](NOTAS_COMPLETAS.md) | Todos los temas en una página (buscar con Ctrl + F) |
| [PREGUNTAS_Y_RESPUESTAS.md](PREGUNTAS_Y_RESPUESTAS.md) | Preguntas abiertas con respuesta modelo y cerradas de práctica |
| [GLOSARIO.md](GLOSARIO.md) | Términos de la A a la Z en una línea |

---

## Acordeón (lo mínimo para sacar 100)

**El reto en 2 líneas:** OT vende el tiempo de su gente; cada consultor sin proyecto (banca) es sueldo que se paga sin cobrar. Le dimos al director en un solo lugar **quién** tiene, **dónde** está y **cuánto le deja**, y encontramos que el problema más caro no es la tarifa sino la banca y la falta de datos.

**Los 5 números:**

| Dato | Valor |
|---|---|
| Personas en banca | 22 |
| Costo de la banca | $1.42 M al mes (factor 1.25) |
| Nómina en proyectos | 47.8% |
| Asignaciones sin fecha de fin | 24 de 31 |
| Registros completos (verde) | 20% |

**Fórmulas:**

| Fórmula | Cálculo |
|---|---|
| Costo por hora | Sueldo integrado × 1.25 ÷ 176 |
| Margen (OT) | (Ingreso − costo) ÷ costo · meta 20-30% |
| Ingreso | Tarifa USD × 18.55 × horas |
| Cotización OT | Semanas × 40 h × tarifa del rol |

**CRISP-DM = las etapas:**

| Fase | Etapa | Qué hicimos |
|---|---|---|
| 1. Negocio | Etapa 1 | Entrevista al director, 3 necesidades |
| 2. Datos | Etapa 2 | 11 tablas de Firebase, perfil y SQL, errores encontrados |
| 3. Preparación | Etapa 3 | Corregido / eliminado / estimado / marcado → tabla 76 × 51 |
| 4. Modelado | Etapas 4 y 5 | Kimball (constelación), SQLite 9 tablas, 12 consultas |
| 5. Evaluación | Reunión 25 nov | Factor 1.20 → 1.25, cotizador |
| 6. Despliegue | Etapa 5, 2a | App Dash (Dirección, Operación, Cotizador, Calidad) + ETL cada lunes |

**Kimball:** 1) proceso → 2) grano → 3) dimensiones → 4) hechos. **Lógico (propuesto):** constelación de 4 hechos, grano colaborador × proyecto × mes. **Físico (implementado):** **estrella** = `fact_asignacion` + 7 dimensiones + 1 puente (9 tablas); grano = un colaborador activo en una asignación al 16 nov 2026. SCD 2 solo propuesto.

**Arquitectura de BI:** fuentes (OLTP) → ETL → data warehouse → data marts (People, Operación, CRM_Clientes) → modelo dimensional + semántico → presentación. Metadatos cruzan todo.

**Gartner:** más gobernanza / menos flexibilidad = plataformas de datos + capa semántica. Más flexibilidad / menos gobernanza = LLM nativas. Líderes MQ 2026: Microsoft, Google (Looker), Tableau, Qlik, ThoughtSpot, AWS.

**"¿Cuál es mejor?"** Depende del caso de uso → criterios → comparar 2 → elegir para OT: Looker + BigQuery (Firebase ya es de Google, capa semántica LookML).

**Trampa #1:** OT mide el margen sobre el **costo**; la lámina de clase, sobre el **ingreso**. Di cuál usas.
