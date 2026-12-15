-- Spark SQL: creacion de la base de datos logica, carga del Parquet extraido por el scraping,
-- y transformacion (derivacion de estancia_dias y departamento) sobre egresos hospitalarios INEN.

CREATE DATABASE IF NOT EXISTS saludfinal;
USE saludfinal;

-- LOAD: tabla cruda sobre el Parquet ya extraido por el scraping automatizado
CREATE TABLE IF NOT EXISTS egresos_raw
USING PARQUET
LOCATION 'hdfs:///raw/salud/egresos_hospitalarios.parquet';

-- TRANSFORM: limpieza y derivacion de columnas via CTAS
DROP TABLE IF EXISTS egresos_clean;
CREATE TABLE egresos_clean
USING PARQUET
AS
SELECT
  HISTORIA,
  SEXO,
  CAST(EDAD AS INT) AS edad,
  CAST(FECHA_INGRESO AS STRING) AS fecha_ingreso,
  CAST(FECHA_EGRESO AS STRING) AS fecha_egreso,
  DATEDIFF(
    TO_DATE(CAST(FECHA_EGRESO AS STRING), 'yyyyMMdd'),
    TO_DATE(CAST(FECHA_INGRESO AS STRING), 'yyyyMMdd')
  ) AS estancia_dias,
  TRIM(SPLIT(TRIM(LUGAR_RESIDENCIA), '-')[0]) AS departamento,
  TRIM(LUGAR_RESIDENCIA) AS lugar_residencia
FROM egresos_raw
WHERE FECHA_INGRESO IS NOT NULL AND FECHA_EGRESO IS NOT NULL;

-- Verificacion
SELECT COUNT(*) AS filas_raw FROM egresos_raw;
SELECT COUNT(*) AS filas_clean FROM egresos_clean;
SELECT departamento, COUNT(*) AS n FROM egresos_clean GROUP BY departamento ORDER BY n DESC;
SELECT MIN(estancia_dias), MAX(estancia_dias), AVG(estancia_dias) FROM egresos_clean;
