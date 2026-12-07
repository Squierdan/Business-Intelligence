-- Pregunta 1: costo total de atención por especialidad, ciudad y mes, con subtotales ROLLUP

SELECT COALESCE(especialidad, 'TOTAL GENERAL') AS especialidad,
       COALESCE(ciudad, CASE WHEN especialidad IS NOT NULL THEN 'Subtotal especialidad' END) AS ciudad,
       COALESCE(anio_mes, CASE WHEN ciudad IS NOT NULL THEN 'Subtotal ciudad' END) AS mes,
       SUM(visitas) AS visitas,
       SUM(costo_total) AS costo_total
FROM mv_cubo_atenciones
GROUP BY ROLLUP (especialidad, ciudad, anio_mes)
ORDER BY GROUPING(especialidad), especialidad,
         GROUPING(ciudad), ciudad,
         GROUPING(anio_mes), anio_mes;

-- Pregunta 1, vista pivotada: una fila por especialidad y ciudad, una columna por mes

SELECT especialidad,
       ciudad,
       SUM(costo_total) FILTER (WHERE anio_mes = '2023-01') AS enero,
       SUM(costo_total) FILTER (WHERE anio_mes = '2023-02') AS febrero,
       SUM(costo_total) FILTER (WHERE anio_mes = '2023-03') AS marzo,
       SUM(costo_total) AS total
FROM mv_cubo_atenciones
GROUP BY especialidad, ciudad
ORDER BY especialidad, ciudad;

-- Pregunta 2: ciudad o ciudades con más emergencias por mes y género

WITH emergencias AS (
    SELECT anio_mes, nombre_mes, genero, ciudad,
           SUM(emergencias) AS emergencias
    FROM mv_cubo_atenciones
    GROUP BY anio_mes, nombre_mes, genero, ciudad
    HAVING SUM(emergencias) > 0
),
ranking AS (
    SELECT *,
           RANK() OVER (PARTITION BY anio_mes, genero ORDER BY emergencias DESC) AS puesto
    FROM emergencias
)
SELECT anio_mes AS mes,
       nombre_mes,
       genero,
       STRING_AGG(ciudad, ', ' ORDER BY ciudad) AS ciudades_con_mas_emergencias,
       MAX(emergencias) AS emergencias
FROM ranking
WHERE puesto = 1
GROUP BY anio_mes, nombre_mes, genero
ORDER BY anio_mes, genero;

-- Pregunta 3: costo promedio por visita por diagnóstico y tipo de seguro, y ciudad o ciudades donde es más alto

WITH por_combinacion AS (
    SELECT diagnostico, tipo_seguro,
           SUM(visitas) AS visitas,
           ROUND(SUM(costo_total) / SUM(visitas), 2) AS costo_promedio
    FROM mv_cubo_atenciones
    GROUP BY diagnostico, tipo_seguro
),
por_ciudad AS (
    SELECT diagnostico, tipo_seguro, ciudad,
           ROUND(SUM(costo_total) / SUM(visitas), 2) AS costo_promedio_ciudad,
           RANK() OVER (PARTITION BY diagnostico, tipo_seguro
                        ORDER BY SUM(costo_total) / SUM(visitas) DESC) AS puesto
    FROM mv_cubo_atenciones
    GROUP BY diagnostico, tipo_seguro, ciudad
)
SELECT c.diagnostico,
       c.tipo_seguro,
       c.visitas,
       c.costo_promedio,
       STRING_AGG(p.ciudad, ', ' ORDER BY p.ciudad) AS ciudades_costo_mas_alto,
       MAX(p.costo_promedio_ciudad) AS costo_promedio_mas_alto
FROM por_combinacion c
JOIN por_ciudad p ON p.diagnostico = c.diagnostico
                 AND p.tipo_seguro = c.tipo_seguro
                 AND p.puesto = 1
GROUP BY c.diagnostico, c.tipo_seguro, c.visitas, c.costo_promedio
ORDER BY c.diagnostico, c.tipo_seguro;

-- Pregunta 3, resumen con CUBE: costo promedio por diagnóstico, por seguro y general

SELECT COALESCE(diagnostico, 'Todos') AS diagnostico,
       COALESCE(tipo_seguro, 'Todos') AS tipo_seguro,
       SUM(visitas) AS visitas,
       ROUND(SUM(costo_total) / SUM(visitas), 2) AS costo_promedio
FROM mv_cubo_atenciones
GROUP BY CUBE (diagnostico, tipo_seguro)
HAVING GROUPING(diagnostico) = 1 OR GROUPING(tipo_seguro) = 1
ORDER BY GROUPING(diagnostico), diagnostico, GROUPING(tipo_seguro), costo_promedio DESC;
