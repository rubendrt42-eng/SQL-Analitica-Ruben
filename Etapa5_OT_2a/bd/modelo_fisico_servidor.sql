-- Modelo dimensional físico, versión para el servidor · OT Consulting · Equipo 1 (TI2006B Gpo 301)
-- Misma estrella de la etapa 5 (1a parte): fact_asignacion + 6 dimensiones + dim_habilidad + puente.
-- Diferencias con modelo_fisico.sql: no lleva el nombre del colaborador ni su esquema de nómina
-- (la app es pública y cada persona se identifica con su ID OTC###), y el dinero va en DOUBLE PRECISION.
-- Corre tal cual en PostgreSQL (Supabase) y en SQLite.

CREATE TABLE dim_colaborador (
    sk_colaborador          INTEGER PRIMARY KEY,
    id_colaborador          TEXT    NOT NULL UNIQUE,          -- llave natural de la app (OTC###)
    tipo_colaborador        TEXT    NOT NULL,
    es_facturable           INTEGER NOT NULL CHECK (es_facturable IN (0, 1)),
    puesto                  TEXT    NOT NULL,
    nivel                   TEXT,
    departamento            TEXT,
    depto_origen            TEXT    NOT NULL,
    ciudad                  TEXT,
    antiguedad_anios        DOUBLE PRECISION,
    baja_programada         INTEGER NOT NULL CHECK (baja_programada IN (0, 1)),
    sueldo_total_integrado  DOUBLE PRECISION,
    costo_faltante          INTEGER NOT NULL CHECK (costo_faltante IN (0, 1)),
    costo_mensual           DOUBLE PRECISION,
    costo_hora              DOUBLE PRECISION,
    tarifa_min_usd_20       DOUBLE PRECISION,
    tarifa_min_usd_30       DOUBLE PRECISION,
    n_habilidades           INTEGER NOT NULL,
    n_avanzado_experto      INTEGER NOT NULL,
    tecnologia_principal    TEXT,
    captura_masiva          INTEGER NOT NULL CHECK (captura_masiva IN (0, 1)),
    estado_banca            TEXT    NOT NULL
        CHECK (estado_banca IN ('Asignado', 'En banca', 'Por confirmar', 'No facturable'))
);

CREATE TABLE dim_proyecto (
    sk_proyecto      INTEGER PRIMARY KEY,                     -- 0 = Sin asignación
    codigo_proyecto  TEXT NOT NULL UNIQUE,
    proyecto         TEXT NOT NULL,
    tipo_proyecto    TEXT NOT NULL
);

CREATE TABLE dim_cliente (
    sk_cliente      INTEGER PRIMARY KEY,                      -- 0 = Sin cliente
    codigo_cliente  TEXT NOT NULL UNIQUE,
    cliente         TEXT NOT NULL
);

CREATE TABLE dim_fecha (
    sk_fecha    INTEGER PRIMARY KEY,                          -- AAAAMMDD; -1 = Sin fecha
    fecha       TEXT,
    anio        INTEGER,
    trimestre   INTEGER CHECK (trimestre BETWEEN 1 AND 4),
    mes         INTEGER CHECK (mes BETWEEN 1 AND 12),
    nombre_mes  TEXT NOT NULL,
    dia         INTEGER,
    dia_semana  TEXT NOT NULL
);

CREATE TABLE dim_detalle_asignacion (
    sk_detalle_asignacion  INTEGER PRIMARY KEY,               -- 0 = No aplica
    rol_en_proyecto        TEXT,                              -- vacío = la app no tiene rol ni puesto
    rol_origen             TEXT NOT NULL,
    es_indefinida          INTEGER CHECK (es_indefinida IN (0, 1)),
    asignacion_vigente     INTEGER CHECK (asignacion_vigente IN (0, 1)),
    ventana_liberacion     TEXT NOT NULL,
    fuera_de_periodo       INTEGER CHECK (fuera_de_periodo IN (0, 1))
);

CREATE TABLE dim_calidad (
    sk_calidad          INTEGER PRIMARY KEY,
    semaforo            TEXT NOT NULL CHECK (semaforo IN ('Verde', 'Amarillo', 'Rojo')),
    campos_por_revisar  TEXT
);

CREATE TABLE dim_habilidad (
    sk_habilidad      INTEGER PRIMARY KEY,
    codigo_habilidad  TEXT NOT NULL UNIQUE,
    descripcion       TEXT NOT NULL,
    tecnologia        TEXT NOT NULL,
    tipo              TEXT NOT NULL,
    nombre_completo   TEXT NOT NULL
);

CREATE TABLE fact_asignacion (
    id_hecho               INTEGER PRIMARY KEY,
    sk_colaborador         INTEGER NOT NULL REFERENCES dim_colaborador (sk_colaborador),
    sk_proyecto            INTEGER NOT NULL REFERENCES dim_proyecto (sk_proyecto),
    sk_cliente             INTEGER NOT NULL REFERENCES dim_cliente (sk_cliente),
    sk_fecha_inicio        INTEGER NOT NULL REFERENCES dim_fecha (sk_fecha),
    sk_fecha_fin           INTEGER NOT NULL REFERENCES dim_fecha (sk_fecha),
    sk_fecha_corte         INTEGER NOT NULL REFERENCES dim_fecha (sk_fecha),
    sk_detalle_asignacion  INTEGER NOT NULL REFERENCES dim_detalle_asignacion (sk_detalle_asignacion),
    sk_calidad             INTEGER NOT NULL REFERENCES dim_calidad (sk_calidad),
    dedicacion             DOUBLE PRECISION,
    horas_mes              DOUBLE PRECISION,
    costo_asignacion_mes   DOUBLE PRECISION,
    ingreso_mes_40usd      DOUBLE PRECISION,
    ingreso_mes_45usd      DOUBLE PRECISION,
    ingreso_mes_50usd      DOUBLE PRECISION,
    margen_40usd           DOUBLE PRECISION,
    margen_45usd           DOUBLE PRECISION,
    margen_50usd           DOUBLE PRECISION,
    costo_banca_mes        DOUBLE PRECISION,
    dias_para_liberarse    INTEGER,
    cuenta_persona         INTEGER NOT NULL CHECK (cuenta_persona IN (0, 1)),
    puntaje_confianza      DOUBLE PRECISION    NOT NULL CHECK (puntaje_confianza BETWEEN 0 AND 1)
);

-- Puente (bridge) de Kimball: una persona tiene muchas habilidades y una habilidad la tienen muchas personas
CREATE TABLE puente_colaborador_habilidad (
    sk_colaborador  INTEGER NOT NULL REFERENCES dim_colaborador (sk_colaborador),
    sk_habilidad    INTEGER NOT NULL REFERENCES dim_habilidad (sk_habilidad),
    nivel           TEXT    NOT NULL CHECK (nivel IN ('Básico', 'Intermedio', 'Avanzado', 'Experto')),
    nivel_num       INTEGER NOT NULL CHECK (nivel_num BETWEEN 1 AND 4),
    PRIMARY KEY (sk_colaborador, sk_habilidad)
);

-- Índices para los filtros que más usa el tablero
CREATE INDEX ix_fact_colaborador ON fact_asignacion (sk_colaborador);
CREATE INDEX ix_fact_proyecto    ON fact_asignacion (sk_proyecto);
CREATE INDEX ix_fact_cliente     ON fact_asignacion (sk_cliente);
CREATE INDEX ix_fact_corte       ON fact_asignacion (sk_fecha_corte);
CREATE INDEX ix_puente_habilidad ON puente_colaborador_habilidad (sk_habilidad, nivel_num);
-- Vista que usa la app: la tabla de hechos unida con sus 6 dimensiones.
-- Todas las uniones son INNER JOIN. No se pierde ningún renglón porque cada dimensión tiene un miembro
-- "desconocido" (sk 0 = Sin asignación / Sin cliente / No aplica, sk -1 = Sin fecha), así que toda llave
-- foránea de la tabla de hechos siempre encuentra su pareja. dim_fecha entra tres veces (rol: inicio, fin y corte).
CREATE VIEW v_asignacion AS
SELECT f.id_hecho,
       f.dedicacion, f.horas_mes, f.dias_para_liberarse, f.cuenta_persona, f.puntaje_confianza,
       c.sk_colaborador, c.id_colaborador, c.tipo_colaborador, c.es_facturable, c.puesto, c.nivel,
       c.departamento, c.ciudad, c.antiguedad_anios, c.sueldo_total_integrado, c.costo_faltante,
       c.n_habilidades, c.n_avanzado_experto, c.tecnologia_principal, c.estado_banca,
       p.sk_proyecto, p.codigo_proyecto, p.proyecto, p.tipo_proyecto,
       cl.sk_cliente, cl.cliente,
       fi.sk_fecha AS sk_fecha_inicio, fi.fecha AS fecha_inicio,
       ff.sk_fecha AS sk_fecha_fin,    ff.fecha AS fecha_fin,
       fc.fecha    AS fecha_corte,
       d.rol_en_proyecto, d.rol_origen, d.es_indefinida, d.ventana_liberacion,
       q.semaforo, q.campos_por_revisar
FROM fact_asignacion f
INNER JOIN dim_colaborador        c  ON c.sk_colaborador         = f.sk_colaborador
INNER JOIN dim_proyecto           p  ON p.sk_proyecto            = f.sk_proyecto
INNER JOIN dim_cliente            cl ON cl.sk_cliente            = f.sk_cliente
INNER JOIN dim_fecha              fi ON fi.sk_fecha              = f.sk_fecha_inicio
INNER JOIN dim_fecha              ff ON ff.sk_fecha              = f.sk_fecha_fin
INNER JOIN dim_fecha              fc ON fc.sk_fecha              = f.sk_fecha_corte
INNER JOIN dim_detalle_asignacion d  ON d.sk_detalle_asignacion  = f.sk_detalle_asignacion
INNER JOIN dim_calidad            q  ON q.sk_calidad             = f.sk_calidad;

-- Vista de habilidades: el puente con sus dos dimensiones (también INNER JOIN).
CREATE VIEW v_habilidad_persona AS
SELECT c.sk_colaborador, c.id_colaborador, c.puesto, c.tipo_colaborador, c.estado_banca, c.sueldo_total_integrado,
       h.sk_habilidad, h.codigo_habilidad, h.tecnologia, h.descripcion, h.nombre_completo, h.tipo,
       b.nivel, b.nivel_num
FROM puente_colaborador_habilidad b
INNER JOIN dim_colaborador c ON c.sk_colaborador = b.sk_colaborador
INNER JOIN dim_habilidad   h ON h.sk_habilidad   = b.sk_habilidad;
