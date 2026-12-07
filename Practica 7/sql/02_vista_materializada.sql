DROP MATERIALIZED VIEW IF EXISTS mv_cubo_atenciones;

CREATE MATERIALIZED VIEW mv_cubo_atenciones AS
SELECT f.anio,
       f.mes,
       f.nombre_mes,
       f.anio_mes,
       c.ciudad,
       e.especialidad,
       g.diagnostico,
       s.tipo_seguro,
       p.genero,
       COUNT(*)                   AS visitas,
       SUM(h.es_emergencia)       AS emergencias,
       SUM(h.dias_estancia)       AS dias_estancia,
       SUM(h.costo_medicina)      AS costo_medicina,
       SUM(h.costo_procedimiento) AS costo_procedimiento,
       SUM(h.costo_total)         AS costo_total
FROM fact_atencion h
JOIN dim_fecha f        ON f.fecha_key = h.fecha_key
JOIN dim_ciudad c       ON c.ciudad_key = h.ciudad_key
JOIN dim_especialidad e ON e.especialidad_key = h.especialidad_key
JOIN dim_diagnostico g  ON g.diagnostico_key = h.diagnostico_key
JOIN dim_seguro s       ON s.seguro_key = h.seguro_key
JOIN dim_paciente p     ON p.paciente_key = h.paciente_key
GROUP BY f.anio, f.mes, f.nombre_mes, f.anio_mes, c.ciudad, e.especialidad,
         g.diagnostico, s.tipo_seguro, p.genero
WITH DATA;

CREATE INDEX ix_mv_cubo_mes_ciudad ON mv_cubo_atenciones (anio_mes, ciudad);
CREATE INDEX ix_mv_cubo_diag_seguro ON mv_cubo_atenciones (diagnostico, tipo_seguro);

REFRESH MATERIALIZED VIEW mv_cubo_atenciones;

SELECT 'fact_atencion' AS origen,
       COUNT(*) AS filas,
       COUNT(*) AS visitas,
       SUM(es_emergencia) AS emergencias,
       SUM(costo_total) AS costo_total
FROM fact_atencion
UNION ALL
SELECT 'mv_cubo_atenciones',
       COUNT(*),
       SUM(visitas),
       SUM(emergencias),
       SUM(costo_total)
FROM mv_cubo_atenciones;
