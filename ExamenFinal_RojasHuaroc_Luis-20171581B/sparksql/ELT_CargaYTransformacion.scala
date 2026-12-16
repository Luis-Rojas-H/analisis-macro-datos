// ELT (Extract ya resuelto por el scraping): Load del Parquet crudo a una base de datos logica Spark SQL/Hive en HDFS, y Transform con CTAS para limpiar y derivar columnas (estancia hospitalaria, departamento).

spark.sql("CREATE DATABASE IF NOT EXISTS saludfinal")
spark.sql("USE saludfinal")

// ---------- LOAD: tabla cruda sobre el Parquet ya extraido por el scraping ----------
spark.sql("""
  CREATE TABLE IF NOT EXISTS egresos_raw
  USING PARQUET
  LOCATION 'hdfs:///raw/salud/egresos_hospitalarios.parquet'
""")
println("Filas en egresos_raw: " + spark.sql("SELECT * FROM egresos_raw").count())

// ---------- TRANSFORM: limpieza y derivacion de columnas, via CTAS ----------
spark.sql("DROP TABLE IF EXISTS egresos_clean")
spark.sql("""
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
  WHERE FECHA_INGRESO IS NOT NULL AND FECHA_EGRESO IS NOT NULL
""")

println("Filas en egresos_clean: " + spark.sql("SELECT * FROM egresos_clean").count())
spark.sql("SELECT departamento, COUNT(*) AS n FROM egresos_clean GROUP BY departamento ORDER BY n DESC").show(25, false)
spark.sql("SELECT MIN(estancia_dias), MAX(estancia_dias), AVG(estancia_dias) FROM egresos_clean").show(false)

println("ELT_OK")
System.exit(0)
