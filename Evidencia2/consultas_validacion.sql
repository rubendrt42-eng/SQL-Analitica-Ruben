-- Consultas del Anexo D de la Evidencia 2.
-- Corren sobre Etapa5_OT_2a/bd/ot_estrella.db (SQLite) y también en PostgreSQL.
-- sqlite3 ../Etapa5_OT_2a/bd/ot_estrella.db < consultas_validacion.sql

-- D.1 Llaves foráneas rotas (todas deben salir en 0)
SELECT 'dim_colaborador' AS dimension, COUNT(*) AS llaves_rotas FROM fact_asignacion f LEFT JOIN dim_colaborador d ON f.sk_colaborador = d.sk_colaborador WHERE d.sk_colaborador IS NULL
UNION ALL SELECT 'dim_proyecto', COUNT(*) FROM fact_asignacion f LEFT JOIN dim_proyecto d ON f.sk_proyecto = d.sk_proyecto WHERE d.sk_proyecto IS NULL
UNION ALL SELECT 'dim_cliente', COUNT(*) FROM fact_asignacion f LEFT JOIN dim_cliente d ON f.sk_cliente = d.sk_cliente WHERE d.sk_cliente IS NULL
UNION ALL SELECT 'dim_fecha (inicio, fin y corte)', COUNT(*) FROM fact_asignacion f LEFT JOIN dim_fecha i ON f.sk_fecha_inicio = i.sk_fecha LEFT JOIN dim_fecha t ON f.sk_fecha_fin = t.sk_fecha LEFT JOIN dim_fecha c ON f.sk_fecha_corte = c.sk_fecha WHERE i.sk_fecha IS NULL OR t.sk_fecha IS NULL OR c.sk_fecha IS NULL
UNION ALL SELECT 'dim_detalle_asignacion', COUNT(*) FROM fact_asignacion f LEFT JOIN dim_detalle_asignacion d ON f.sk_detalle_asignacion = d.sk_detalle_asignacion WHERE d.sk_detalle_asignacion IS NULL
UNION ALL SELECT 'dim_calidad', COUNT(*) FROM fact_asignacion f LEFT JOIN dim_calidad d ON f.sk_calidad = d.sk_calidad WHERE d.sk_calidad IS NULL;

-- D.2 Reconstrucción: al unir todo deben salir 76 renglones
SELECT COUNT(*) AS renglones_unidos FROM fact_asignacion f
JOIN dim_colaborador c ON f.sk_colaborador = c.sk_colaborador
JOIN dim_proyecto p ON f.sk_proyecto = p.sk_proyecto
JOIN dim_cliente cl ON f.sk_cliente = cl.sk_cliente
JOIN dim_fecha fi ON f.sk_fecha_inicio = fi.sk_fecha
JOIN dim_fecha ff ON f.sk_fecha_fin = ff.sk_fecha
JOIN dim_fecha fc ON f.sk_fecha_corte = fc.sk_fecha
JOIN dim_detalle_asignacion d ON f.sk_detalle_asignacion = d.sk_detalle_asignacion
JOIN dim_calidad q ON f.sk_calidad = q.sk_calidad;

-- D.3 Nómina mensual por estado (factor 1.25)
SELECT estado_banca, COUNT(*) AS personas, ROUND(SUM(sueldo_total_integrado * 1.25), 0) AS costo_mensual
FROM dim_colaborador GROUP BY estado_banca ORDER BY costo_mensual DESC;

-- D.4 Margen sobre costo por proyecto a 45 USD/h y tipo de cambio 18.55
SELECT p.proyecto, COUNT(*) AS personas,
       ROUND(SUM(c.sueldo_total_integrado * 1.25 / 176 * f.horas_mes), 0) AS costo_mes,
       ROUND(SUM(45 * 18.55 * f.horas_mes), 0) AS ingreso_mes,
       ROUND((SUM(45 * 18.55 * f.horas_mes) - SUM(c.sueldo_total_integrado * 1.25 / 176 * f.horas_mes))
             / SUM(c.sueldo_total_integrado * 1.25 / 176 * f.horas_mes) * 100, 1) AS margen_pct
FROM fact_asignacion f
JOIN dim_colaborador c ON f.sk_colaborador = c.sk_colaborador
JOIN dim_proyecto p ON f.sk_proyecto = p.sk_proyecto
WHERE f.sk_proyecto <> 0
GROUP BY p.proyecto ORDER BY margen_pct;

-- D.5 Semáforo de calidad
SELECT q.semaforo, COUNT(*) AS registros, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM fact_asignacion), 1) AS porcentaje
FROM fact_asignacion f JOIN dim_calidad q ON f.sk_calidad = q.sk_calidad
GROUP BY q.semaforo ORDER BY registros DESC;
