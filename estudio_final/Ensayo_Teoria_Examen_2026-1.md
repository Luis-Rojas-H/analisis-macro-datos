# Ensayo Parte 1 — basado en Examen Final 2026-1

**PDF origen:** `Examen Final 2026-1-p1 (1).pdf`  
**Desarrollo con figuras:** `Guia_Estudio_Examen_Final_CC531.md` → sección ★ PRIORIDAD MÁXIMA  
**PDF tablet:** `Guia_Estudio_Examen_Final_CC531_TABLET.pdf` (bloques ★ A–E al inicio)

## Las 6 preguntas (tal cual el ciclo anterior)

1. Graficar y describir los componentes de la interfaz de programación de **Spark SQL**.  
2. Graficar y describir el stack de ML **Michelangelo de Uber**.  
3. Graficar y describir los casos de limitación de **MapReduce Hadoop** y cómo lo soluciona **Spark**.  
4. Graficar y describir la integración de Spark con **datos de transmisión**.  
5. Mencionar y describir los principales puntos clave de la **interfaz de programación de Spark**.  
6. Describir y graficar cómo trabaja Spark para procesar **Streaming**.

## Método de estudio (45–50 min)

1. Cierra todas las guías.  
2. Responde las 6 en hoja (diagrama + 4–6 bullets). Máximo 8 min por pregunta.  
3. Corrige con la sección ★ de `Guia_Estudio_Examen_Final_CC531.md`.  
4. Al día siguiente: solo las que fallaste.

## Chuleta de 30 segundos por pregunta

| # | Chuleta |
|---|---|
| 1 | SparkSession → SQL/DF → Catalog → Catalyst → Tungsten → Parquet/JDBC/Hive |
| 2 | Datos (HDFS/Kafka/Cassandra) → Cómputo (Spark/Samza) → Modelos (MLLib/XGB/TF) → ciclo manage…monitor |
| 3 | MR: disco, iterativo malo, latencia → Spark: memoria, DAG, cache, unificado |
| 4 | Fuente (Kafka) → motor streaming → sink; checkpoint |
| 5 | Lazy vs acción; Driver/Executor; partición; shuffle; cache; linaje |
| 6 | Micro-lotes + ventanas + sink + checkpoint; mismos operators que batch |
