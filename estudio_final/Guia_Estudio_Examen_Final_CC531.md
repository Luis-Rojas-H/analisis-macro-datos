# Guía de estudio — Examen Final CC531 A (2026-2)

**Curso:** Análisis en Macrodatos  
**Documento base:** `Finalcc531_262.pdf`  
**Objetivo:** entender desde cero lo necesario para la Parte 1 (teoría, 6 pts) y la Parte 2 (clúster + ELT + ML, 14 pts).

**PDF para tablet (con figuras y zonas de notas):** `Guia_Estudio_Examen_Final_CC531_TABLET.pdf`

Esta guía está anclada en fuentes oficiales y papers clásicos (al final hay bibliografía). No sustituye los manuales de la semana 15 del aula virtual: esos son la referencia operativa de versiones y comandos de clase.

---

## 0. Qué pide el examen (mapa mental)

### Parte 1 — Teoría [6 pts]
6 preguntas individuales, en hoja, en laboratorio. Esperable: MapReduce, HDFS, Spark (RDD / lazy / acciones), Spark SQL / Metastore, métricas ML, speedup / paralelismo.

### Parte 2 — Proyecto [14 pts]
| Bloque | Qué tienes que demostrar |
|---|---|
| Clúster | Spark + HDFS multimodo: 1 maestro (NameNode + Spark Master) y ≥2 esclavos (DataNode + Worker) |
| Comparación | Misma carga en clúster vs VM de un solo nodo |
| Datos | Dataset **SALUD** de PNDA, no usado en evaluaciones previas; citar fuente, fecha, papers |
| Scraping | Extracción automatizada desde PNDA con Spark (sin bajar CSV a mano) |
| ELT | Extract → Load (Parquet en HDFS) → Transform con Spark SQL + BD lógica (.db / Metastore) |
| Hive Metastore | Crear/gestionar bases lógicas vía Spark SQL |
| ML | MLP y SVM (regresión / campos decimales); Random Forest y KNN (clasificación) |
| Métricas | Clasificación: Accuracy, Precision, Recall, F1 · Regresión: RMSE, MSE, MAE, R² |
| Rendimiento | Tiempos, speedup, CPU y memoria; capturas `htop` / monitor |
| Entrega | Informe, presentación ≤12 min, códigos `.scala`, JSON, Parquet, scripts ELT, demo en vivo |

**Orden de aprendizaje recomendado**

1. Big Data y MapReduce  
2. HDFS  
3. Spark Core (RDD)  
4. Spark SQL + Hive Metastore + Parquet  
5. ELT vs ETL  
6. Métricas y modelos ML  
7. Paralelismo y speedup  
8. Integrar: scraping → ELT → ML → tablas comparativas  

---

## ★ PRIORIDAD MÁXIMA — Parte 1 según el examen del ciclo anterior (2026-1)

> **Fuente:** `Examen Final 2026-1-p1 (1).pdf` — CC531A Análisis en Macrodatos, Parte 1 Teoría.  
> En ese ciclo pidieron **6 preguntas** del tipo *«graficar y describir… según lo visto en clase»*.  
> Aunque tu ciclo sea 2026-2, este patrón es el mejor ensayo: **diagrama + 4–6 frases + ejemplo**.  
> Practica cada una en hoja en blanco en ≤8 minutos.

### Las 6 preguntas exactas del 2026-1

| # | Pregunta (enunciado original, resumido) | Qué debes entregar en la hoja |
|---|---|---|
| 1 | Graficar y describir los componentes de la **interfaz de programación de Spark SQL** | Diagrama de capas + rol de cada pieza |
| 2 | Graficar y describir el **stack de ML Michelangelo de Uber** | Capas datos → cómputo → modelos → ciclo de vida |
| 3 | Graficar y describir las **limitaciones de MapReduce Hadoop** y **cómo las soluciona Spark** | Tabla/dibujo lado a lado |
| 4 | Graficar y describir la **integración de Spark con datos de transmisión** (streaming) | Fuentes → motor → sinks |
| 5 | Mencionar y describir los **puntos clave de la interfaz de programación de Spark** | RDD/DF/Dataset, lazy, driver/executors… |
| 6 | Describir y graficar **cómo trabaja Spark para procesar Streaming** | Micro-lotes / Structured Streaming + checkpoint |

---

### Pregunta 1 — Interfaz de programación de Spark SQL

![Spark SQL API](figs/fig_spark_sql_api.jpg)

**Dibujo (de abajo hacia arriba):**

```text
┌─────────────────────────────────────────┐
│  spark.sql("SELECT …")  ·  DataFrame API │  ← tú programas aquí
├─────────────────────────────────────────┤
│  Catalog / Hive Metastore                 │  ← nombres de BD/tablas
├─────────────────────────────────────────┤
│  Catalyst Optimizer                       │  ← plan lógico → físico
├─────────────────────────────────────────┤
│  Tungsten (ejecución / memoria)           │  ← corre el plan
├─────────────────────────────────────────┤
│  Data Sources: Parquet · JDBC · Hive · CSV│  ← lee/escribe
└─────────────────────────────────────────┘
         SparkSession (punto de entrada)
```

**Qué decir (memorizar):**

1. **SparkSession:** puerta de entrada unificada (`spark` en el shell).  
2. **Dos APIs equivalentes:** SQL textual (`spark.sql`) y API tipada/DataFrame (`df.select`, `groupBy`).  
3. **Catalog / Metastore:** sabe qué tablas existen y dónde están (HDFS/Parquet).  
4. **Catalyst:** optimiza el plan (pushdown de filtros, proyección, joins).  
5. **Data Sources:** Parquet (columnar), JDBC, Hive, CSV, etc.  
6. **Tungsten:** ejecución eficiente en memoria/código generado.

**Ejemplo mínimo:** `spark.read.parquet(...).createOrReplaceTempView("t"); spark.sql("SELECT COUNT(*) FROM t")`.

**Autoevaluación:** dibuja las 5 capas sin mirar; nombra Catalyst en una frase.

---

### Pregunta 2 — Stack Michelangelo (Uber)

![Michelangelo](figs/fig_michelangelo.jpg)

**Idea en una frase:** plataforma interna de Uber para **poner ML en producción de punta a punta** (no solo entrenar un modelo en un notebook).

**Dibujo por capas (versión clásica de clase / blog 2017):**

```text
┌──────────────────────────────────────────────────┐
│  Ciclo de vida: gestionar → entrenar → evaluar →  │
│  desplegar → predecir → monitorear                │
├──────────────────────────────────────────────────┤
│  Modelos / libs: MLLib · XGBoost · TensorFlow     │
├──────────────────────────────────────────────────┤
│  Cómputo: Spark (batch/features) · Samza (stream) │
├──────────────────────────────────────────────────┤
│  Datos: HDFS · Kafka · Cassandra (+ data lake)    │
└──────────────────────────────────────────────────┘
     Serving online (baja latencia)  |  jobs offline (entrenamiento)
```

**Puntos que suelen pedir:**

- Une **infra de datos** (HDFS, Kafka) con **entrenamiento** (Spark/MLLib/XGBoost/TF) y **serving**.  
- Separa (o coordina) mundo **offline** (features históricas, train) y **online** (predicción en tiempo casi real).  
- Objetivo: estandarizar el ciclo ML a escala Uber (muchos modelos, muchos equipos).  
- En evoluciones posteriores aparecen feature store (Palette), registry, control plane, etc.; si en clase vieron solo el diagrama clásico, quédate con las capas de arriba.

**Autoevaluación:** nombra 3 sistemas open source del stack y el flujo manage→monitor.

---

### Pregunta 3 — Limitaciones de MapReduce y cómo las resuelve Spark

![MapReduce vs Spark](figs/fig_mr_vs_spark.jpg)

| Limitación MapReduce (Hadoop) | Cómo lo ataca Spark |
|---|---|
| Escribe a **disco** entre Map y Reduce (y entre jobs) | DAG en **memoria**; reusa datos con `cache`/`persist` |
| Malo para algoritmos **iterativos** (ML: muchas pasadas) | Misma data en RAM entre iteraciones |
| Latencia alta; no sirve para **interactivo** | Shell / notebooks; respuestas en segundos |
| Un job = un patrón rígido Map→Reduce | API rica: SQL, ML, Graph, Streaming en un motor |
| Encadenar jobs es pesado (I/O + arranque) | Un solo contexto; stages en un DAG |

**Dibujo oral de 20 s:**  
«MapReduce materializa en disco cada etapa. Spark arma un DAG lazy, ejecuta en memoria cuando puede, y con linaje puede recomputar particiones si un nodo falla.»

**Autoevaluación:** da 3 limitaciones + 3 soluciones sin tabla.

---

### Pregunta 4 — Integración de Spark con datos de transmisión

![Spark Streaming](figs/fig_spark_streaming.jpg)

**Dibujo:**

```text
Fuentes de streaming          Motor Spark              Destinos (sinks)
─────────────────        ───────────────────        ──────────────────
Kafka / sockets /        Structured Streaming   →   consola, Kafka,
archivos que llegan      (o DStream clásico)        HDFS/Parquet, JDBC
en una carpeta           micro-lotes o continuo
```

**Qué describir:**

1. Spark no sustituye a Kafka: **Kafka (u otra fuente) aporta el flujo**; Spark **procesa**.  
2. Modelo típico de clase: **micro-batches** — trozos pequeños de datos tratados casi como batch.  
3. **Structured Streaming:** API de DataFrame/SQL sobre un stream; “tabla infinita”.  
4. Integración con el resto del stack: mismo `SparkSession`, puedes mezclar batch histórico + stream.  
5. **Checkpointing** a HDFS para recuperación ante fallos.

**Autoevaluación:** dibuja fuente → motor → sink y nombra Kafka + checkpoint.

---

### Pregunta 5 — Puntos clave de la interfaz de programación de Spark

Lista para escribir tal cual en la hoja:

1. **Abstracciones:** RDD (bajo nivel), DataFrame / Dataset (con esquema; preferidas hoy).  
2. **Transformaciones vs acciones:** transformaciones son **lazy**; acciones (`count`, `collect`, `write`, `show`) **disparan** el cómputo.  
3. **SparkSession / SparkContext:** punto de entrada; el **Driver** orquesta; **Executors** ejecutan tasks.  
4. **Particiones:** paralelismo = trabajar por trozos en varios nodos.  
5. **Shuffle:** redistribución por clave (caro); aparece en `reduceByKey`, `join`, `groupBy`.  
6. **Persistencia:** `cache`/`persist` si reutilizas el mismo dataset.  
7. **APIs unificadas:** Core + SQL + MLlib + Streaming sobre el mismo motor.  
8. **Tolerancia a fallos por linaje:** no hace falta replicar todo en RAM; se recomputa desde el plan.

**Frase de cierre:** «Programas transformaciones; Spark arma un DAG; una acción lo ejecuta en el clúster.»

---

### Pregunta 6 — Cómo trabaja Spark para procesar Streaming

**Descripción (versión examen):**

1. Llegan datos continuos (Kafka, socket, archivos nuevos).  
2. El motor los corta en **micro-lotes** (intervalos de tiempo) *o* los trata como query continua (Structured Streaming).  
3. Sobre cada lote aplica las mismas transformaciones que en batch (`map`, `reduceByKey`, SQL, ventanas).  
4. **Ventanas (window):** agrega por intervalos (p.ej. suma cada 10 s).  
5. Escribe resultados a un **sink**.  
6. Guarda **checkpoint** / offsets para no reprocesar de más tras un fallo.  
7. El Driver coordina; los Executors procesan las particiones de cada micro-lote.

**Mini-diagrama:**

```text
t0        t1        t2        t3
| lote 1 | lote 2 | lote 3 | …
    \________/ 
   transform + window
         ↓
       sink + checkpoint
```

**Autoevaluación:** explica micro-lote vs “tabla infinita” en 3 frases.

---

### Ensayo tipo laboratorio (45–50 min)

1. Cierra el PDF.  
2. En hoja: responde las **6** solo con dibujo + bullets (8 min c/u como máximo).  
3. Abre de nuevo y corrige con esta sección.  
4. Repite al día siguiente solo las que fallaste.

**Checklist pre-Parte 1**

- [ ] Spark SQL: 5 capas dibujadas  
- [ ] Michelangelo: 4 capas + ciclo manage→monitor  
- [ ] MR vs Spark: 4 contrastes  
- [ ] Streaming: fuente–motor–sink + checkpoint  
- [ ] Interfaz Spark: lazy, driver/executor, shuffle  
- [ ] Streaming interno: micro-lotes + ventanas  

---

## 1. Big Data: por qué existe este curso

### Idea
Cuando los datos no caben (o no conviene) en una sola máquina, se reparte **almacenamiento** y **cómputo** entre varios nodos. Hadoop/Spark son herramientas para eso.

### Tres problemas clásicos
1. **Volumen:** archivos de GB/TB.  
2. **Paralelismo:** partir el trabajo sin que el programador gestione a mano sockets, fallos y reintentos.  
3. **Localidad de datos:** mover el cálculo hacia donde están los datos (no al revés).

### Qué debes poder explicar en 30 s
“Un clúster separa maestro (coordina) de trabajadores (ejecutan). HDFS guarda bloques replicados; Spark ejecuta transformaciones perezosas sobre particiones y materializa resultados con acciones.”

---

## 2. MapReduce (teoría crítica)

### Fuentes
- Dean & Ghemawat, *MapReduce: Simplified Data Processing on Large Clusters* (OSDI 2004): https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/  
- Hadoop MapReduce Tutorial: https://hadoop.apache.org/docs/current/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html  

### Modelo
El programador escribe dos funciones:

1. **Map** `(k1, v1) → lista(k2, v2)`  
   Lee un registro y emite pares intermedios.
2. **Reduce** `(k2, lista(v2)) → lista(v2')`  
   Recibe **una clave** y **todos** sus valores, y los combina.

Entre map y reduce el framework hace **shuffle/sort**: agrupa por clave y mueve datos por la red.

### Ejemplo canónico: WordCount
```
map(doc, texto):
  for palabra in texto:
    emit(palabra, 1)

reduce(palabra, counts):
  emit(palabra, sum(counts))
```

### Conceptos que suelen preguntar
| Concepto | Qué es |
|---|---|
| Split / InputSplit | Trozo de entrada que procesa un map task |
| Combiner | “Mini-reduce” local en el mapper para bajar tráfico de red |
| Partitioner | Decide a qué reducer va cada clave (típicamente `hash(key) % R`) |
| Shuffle | Transferencia + ordenación de salidas de map hacia reducers |
| Fault tolerance | Si un task falla, se reejecuta; el maestro reasigna |

### MapReduce en Spark (equivalencia mental)
En RDD no escribes clases `Mapper`/`Reducer` de Hadoop; usas:
- `map` / `flatMap` / `filter` (fase map-like)
- `reduceByKey` / `aggregateByKey` / `join` (fase reduce-like + shuffle)

`reduceByKey` es preferible a `groupByKey` porque **combina localmente** antes del shuffle (idea del combiner).

### Autoevaluación
1. Diferencia map y reduce.  
2. ¿Qué hace el shuffle?  
3. ¿Por qué un combiner ayuda?  
4. Expresa “máximo por tipo” como MapReduce.  
5. Expresa “promedio por año” como MapReduce (suma + conteo).

---

## 3. HDFS (el disco del clúster)

### Fuente
- HDFS Architecture: https://hadoop.apache.org/docs/current/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html  
- Cluster Setup: https://hadoop.apache.org/docs/current/hadoop-project-dist/hadoop-common/ClusterSetup.html  

### Arquitectura master/slave
| Rol | Función |
|---|---|
| **NameNode** | Metadatos: árbol de directorios, permisos, mapa bloque→DataNodes. **Los datos de usuario no pasan por el NameNode**. |
| **DataNode** | Guarda bloques reales en disco local; atiende lecturas/escrituras; manda heartbeat y blockreport. |

### Ideas clave
- Un archivo se parte en **bloques** (p. ej. 128 MB) y se **replica** (factor típico 3 en producción; en lab puede ser 1–2).  
- El cliente pregunta al NameNode “¿dónde está el bloque?” y luego lee/escribe **directo** con DataNodes.  
- En tu examen: maestro = NameNode (+ Spark Master); esclavos = DataNodes (+ Spark Workers).

### Comandos mentales (no memorices flags raros; entiende el flujo)
```text
hdfs dfs -mkdir /datos
hdfs dfs -put archivo.csv /datos/
hdfs dfs -ls /datos
hdfs dfs -cat /datos/...
```

### Autoevaluación
1. ¿Qué guarda el NameNode y qué no?  
2. ¿Por qué replicar bloques?  
3. Dibuja de memoria: cliente ↔ NameNode ↔ DataNodes.  
4. En el final, ¿qué corre en el maestro y qué en los esclavos?

---

## 4. Apache Spark Core

### Fuentes
- Overview: https://spark.apache.org/docs/latest/  
- RDD Programming Guide: https://spark.apache.org/docs/latest/rdd-programming-guide.html  
- Cluster Mode Overview: https://spark.apache.org/docs/latest/cluster-overview.html  

### Piezas del clúster Spark
| Componente | Rol |
|---|---|
| **Driver** | Programa principal; arma el DAG; pide recursos |
| **Cluster Manager / Master** | Asigna workers (Standalone, YARN, etc.) |
| **Worker / Executor** | Ejecuta tasks sobre particiones |

En el enunciado: Master Spark en la VM maestra; Workers en las esclavas.

### RDD
**Resilient Distributed Dataset:** colección inmutable, particionada, tolerante a fallos (linaje).

Creación típica:
```scala
val rdd = sc.textFile("hdfs://master:9000/ruta/archivo.csv")
```

### Transformaciones vs acciones
| Tipo | Qué hace | ¿Ejecuta ya? | Ejemplos |
|---|---|---|---|
| Transformación | Define un nuevo RDD | No (lazy) | `map`, `filter`, `flatMap`, `reduceByKey`, `join`, `sortBy` |
| Acción | Obliga a calcular y produce resultado | Sí | `collect`, `count`, `saveAsTextFile`, `reduce`, `take` |

Por eso “nada corre” hasta un `collect`/`save`/`count`.

### Narrow vs wide (shuffle)
- **Narrow:** cada partición depende de pocas particiones padre (`map`, `filter`).  
- **Wide:** hay **shuffle** (`reduceByKey`, `groupByKey`, `join`, `sortByKey`).  

Un “MapReduce” en el sentido del curso suele ser una transformación ancha (shuffle) o una cadena de ellas.

### Persistencia
```scala
rdd.cache()      // o persist()
```
Si un RDD se reutiliza en varios jobs, cachearlo evita recomputar el linaje.

### Autoevaluación
1. ¿Qué es lazy evaluation y para qué sirve?  
2. Diferencia transformación y acción.  
3. Da 3 ejemplos de operación con shuffle.  
4. ¿Quién es el Driver?  
5. Relaciona Spark Master/Worker con HDFS NameNode/DataNode en tu topología del examen.

---

## 5. Spark SQL, DataFrames, Parquet y Hive Metastore

### Fuentes
- Spark SQL Guide: https://spark.apache.org/docs/latest/sql-programming-guide.html  
- Hive Tables in Spark: https://spark.apache.org/docs/latest/sql-data-sources-hive-tables.html  
- Data Sources (Parquet): https://spark.apache.org/docs/latest/sql-data-sources-parquet.html  

### DataFrame
Tabla distribuida con **esquema** (columnas con tipos). El motor Catalyst puede optimizar el plan.

Operaciones típicas del curso:
```scala
df.filter($"valor" > 0)
  .groupBy("anio", "categoria")
  .agg(sum("valor"), avg("valor"))
  .orderBy(desc("suma"))

df1.join(df2, Seq("id"), "inner")   // también left, right, full
```

Vistas temporales:
```scala
df.createOrReplaceTempView("hechos")
spark.sql("SELECT ... FROM hechos JOIN ...")
```

### Parquet
Formato columnar: comprime bien, permite leer solo columnas necesarias. En el final, evidencia de datos en **Parquet en HDFS**.

```scala
df.write.mode("overwrite").parquet("hdfs://master:9000/salud/raw/")
val df2 = spark.read.parquet("hdfs://master:9000/salud/raw/")
```

### Hive Metastore (lo que pide el enunciado)
El **metastore** es el catálogo: guarda nombres de bases, tablas, esquemas y ubicación de archivos.

- Sin metastore persistente, las tablas “mueren” al cerrar la sesión.  
- Con Hive support, puedes hacer `CREATE DATABASE`, `CREATE TABLE`, `USE db`, y Spark SQL ve tablas lógicas aunque los datos físicos estén en HDFS (Parquet, etc.).

Idea de configuración (concepto; sigue el manual de clase):
```xml
<!-- hive-site.xml (idea) -->
<property>
  <name>hive.metastore.uris</name>
  <value>thrift://master:9083</value>
</property>
```
Y sesión con soporte Hive:
```scala
val spark = SparkSession.builder()
  .appName("final")
  .enableHiveSupport()
  .getOrCreate()
```

### Base de datos lógica (.db) + HDFS
“Lógica” = metadatos en metastore.  
“Física” = archivos en HDFS (`/user/hive/warehouse/...` o ruta que indiques).

Flujo mental del examen:
1. Extraes datos → Parquet en HDFS (**Load**).  
2. Registras tablas / haces `CREATE TABLE ... USING parquet LOCATION 'hdfs://...'` (**catálogo**).  
3. Transformas con SQL/DataFrame leyendo **desde esas tablas**, no releyendo CSV locales.

### Autoevaluación
1. Diferencia RDD y DataFrame.  
2. ¿Qué gana Spark SQL con el esquema?  
3. ¿Para qué sirve el Metastore?  
4. ¿Dónde viven los bytes de una tabla Parquet?  
5. Diferencia vista temporal vs tabla en metastore.

---

## 6. ETL vs ELT (el enunciado pide ELT)

| | ETL | ELT |
|---|---|---|
| Orden | Extract → **Transform** → Load | Extract → **Load** → Transform |
| Dónde se transforma | Antes / fuera del almacén final | Dentro del motor (Spark SQL sobre HDFS/BD lógica) |
| En tu final | — | Scraping → Parquet HDFS → transforms SQL/ML desde la BD |

### Flujo ELT del examen (para dibujar)
```text
PNDA (web)
   │  Extract (scraping automatizado con Spark)
   ▼
Parquet en HDFS          ← Load (datos crudos/semilimpio)
   │
   ▼
Metastore / BD lógica    ← registro de tablas
   │  Transform (Spark SQL: limpia, deriva labels, features)
   ▼
Tablas listas para ML y consultas
```

Debes poder explicar **por qué** ELT: el clúster ya tiene CPU/memoria y datos locales en HDFS; conviene transformar de forma distribuida *después* de cargar.

---

## 7. Web scraping automatizado con Spark (concepto)

El enunciado pide **identificar, extraer y cargar** desde PNDA **sin descargar CSV a mano**.

### Qué estudiar (idea, no un scraper concreto)
1. Cómo PNDA expone datasets (página CKAN / API de `datosabiertos.gob.pe`: listar paquetes, resources, URL de descarga).  
2. En el driver (o con `parallelize` de URLs): descubrir el resource de salud elegido.  
3. Descargar el contenido (HTTP) y parsear a DataFrame.  
4. Escribir Parquet a HDFS.  
5. Dejar el proceso **reproducible** (script `.scala` / job).

### Qué debe verse en el informe
- Diagrama de arquitectura del scraping.  
- Evidencia de Parquet en HDFS.  
- Que no fue “clic → Guardar como” manual.

### Advertencias
- Respeta términos de uso / no satures el portal.  
- Guarda URL, fecha de publicación y nombre del dataset (obligatorio en informe/presentación).  
- Dataset de **SALUD**, no usado en PCs anteriores, preferible reciente.

---

## 8. Machine Learning con Spark MLlib

### Fuente principal
- Classification and regression: https://spark.apache.org/docs/latest/ml-classification-regression.html  
- Evaluation metrics: https://spark.apache.org/docs/latest/mllib-evaluation-metrics.html  

### Supervisado en una frase
Tienes `features` (vector numérico) y `label` (objetivo). Entrenamiento → modelo → predicción en test → métricas.

### Pipeline típico en Spark ML
```text
Datos tabla
  → limpieza / casting
  → StringIndexer / OneHotEncoder (si categóricas)
  → VectorAssembler → columna "features"
  → train/test split
  → Estimator.fit(train)
  → model.transform(test)
  → Evaluator
```

### Modelos que pide el enunciado

#### A) Multilayer Perceptron (MLP)
En Spark ML oficial: **`MultilayerPerceptronClassifier`** (clasificación feedforward).  
Capas: entrada (#features) → ocultas → salida (#clases). Entrena con backpropagation; pérdida logística; optimizador L-BFGS (doc oficial).

> Nota práctica: Spark no trae un “MLPRegressor” estándar en `spark.ml` como el clasificador. Si el enunciado habla de “regresión MLP”, en la defensa aclara: usas MLP sobre un target derivado (p. ej. discretizado) **o** usas MLP como clasificador con features/labels decimales construidos; documenta la decisión. Para **métricas de regresión** del enunciado (RMSE, etc.) necesitas un modelo de regresión real (p. ej. `LinearRegression`, `RandomForestRegressor`) o un target continuo con el estimador adecuado.

#### B) SVM
En Spark ML: **`LinearSVC`** — SVM lineal para **clasificación binaria**, optimiza Hinge Loss.  
Si necesitas “regresión tipo SVM”, conceptualmente existe SVR, pero en Spark ML lo habitual del curso es LinearSVC; justifica el uso y el label binario derivado de un campo decimal (umbral).

#### C) Random Forest
- `RandomForestClassifier`  
- `RandomForestRegressor`  
Ensemble de árboles; bueno como baseline robusto. Ideal para una de las consultas de clasificación.

#### D) KNN
**K-Nearest Neighbors** no está como Estimator de primera clase en `spark.ml` (DataFrame API).  
Para el examen debes:
1. Entender el algoritmo: clase = mayoría (o distancia) entre los *k* vecinos más cercanos en espacio de features.  
2. Implementarlo (RDD/DataFrame a mano, o librería auxiliar) **o** usar una estrategia documentada y defendible.  
3. En teoría: complejidad, sensibilidad a escala (hay que normalizar), elección de *k*.

### Features decimales
El enunciado insiste en “campos decimales”. Estudia:
- Elegir columnas numéricas reales del dataset de salud.  
- Si no hay label: **derivarlo** (umbrales, cuantiles, categorías clínicas/admin).  
- Estandarizar (`StandardScaler`) especialmente para SVM/KNN/MLP.

---

## 9. Métricas (memoriza fórmulas y significado)

### Clasificación (fuente: docs MLlib Evaluation Metrics)

Matriz de confusión (binaria):
- **TP** acierto positivo · **TN** acierto negativo  
- **FP** falso positivo · **FN** falso negativo  

| Métrica | Fórmula | Lectura oral |
|---|---|---|
| **Accuracy** | `(TP+TN) / N` | % de aciertos totales (engaña si hay desbalance) |
| **Precision** | `TP / (TP+FP)` | De lo que predije positivo, ¿cuánto era correcto? |
| **Recall** | `TP / (TP+FN)` | De los positivos reales, ¿cuántos encontré? |
| **F1** | `2 * P * R / (P + R)` | Equilibrio precision–recall |

### Regresión
| Métrica | Fórmula | Lectura |
|---|---|---|
| **MSE** | media `(y - ŷ)²` | Penaliza fuerte los errores grandes |
| **RMSE** | `√MSE` | Misma unidad que `y` |
| **MAE** | media `|y - ŷ|` | Error absoluto promedio; más robusta a outliers que MSE |
| **R²** | `1 - SS_res/SS_tot` | Proporción de varianza explicada (1 = perfecto; puede ser negativo) |

En Spark:
```scala
// clasificación
new MulticlassClassificationEvaluator()
  .setMetricName("f1") // o "accuracy", etc.

// regresión
new RegressionEvaluator()
  .setMetricName("rmse") // "mse", "mae", "r2"
```

### Curvas de pérdida (training loss)
El enunciado pide **gráficos de pérdida de entrenamiento**.
- En MLP: la pérdida baja (en general) a lo largo de iteraciones/épocas.  
- Guarda historial si el API lo permite, o registra la métrica de evaluación por iteración/checkpoint.  
- Interpreta: si baja y se estabiliza → convergió; si oscila → lr/k/regularización; si train baja y test empeora → overfitting.

---

## 10. Rendimiento: clúster vs un nodo

### Speedup
\[
S(p) = \frac{T_1}{T_p}
\]
- \(T_1\): tiempo en 1 nodo (o baseline single-node).  
- \(T_p\): tiempo con el clúster (p workers / configuración del lab).  

Speedup ideal ≈ p; en la práctica menor por:
- shuffle / red  
- desbalance de particiones  
- overhead del driver  
- I/O HDFS  
- que el dataset sea “pequeño” (no amortiza el clúster)

### Qué medir (tabla del enunciado)
Para **cada** trabajo / modelo:
- tiempo de ejecución  
- speedup  
- CPU promedio  
- memoria promedio  

Y **explicar** la salida (no solo pegar números).

### Evidencia visual
- `htop` / monitor en maestro y workers durante el job.  
- Spark UI (jobs, stages, shuffle read/write).  
- Que se vea trabajo en varios nodos (paralelismo real).

### Autoevaluación
1. Define speedup.  
2. Da 3 razones por las que el speedup no es lineal.  
3. ¿Por qué a veces el single-node gana en datasets chicos?

---

## 11. Parte 1 (teoría): cómo estudiar para las 6 preguntas

No hay banco oficial público de las 6 preguntas. Estudia para **explicar y dibujar**:

### Checklist de dominios
- [ ] MapReduce: map, reduce, shuffle, combiner, WordCount  
- [ ] HDFS: NameNode, DataNode, bloques, replicación  
- [ ] Spark: RDD, lazy, transformación/acción, shuffle, cache  
- [ ] Cluster: Master/Worker + NameNode/DataNode juntos  
- [ ] Spark SQL: DataFrame, Catalyst (idea), joins, groupBy  
- [ ] Metastore / tablas lógicas vs archivos en HDFS  
- [ ] ELT vs ETL  
- [ ] Parquet (por qué columnar)  
- [ ] MLP, SVM, RF, KNN (idea + cuándo usar)  
- [ ] Accuracy/Precision/Recall/F1 y RMSE/MSE/MAE/R²  
- [ ] Speedup y cuellos de botella  

### Formato de respuesta en hoja (plantilla)
1. Definición en 1–2 líneas.  
2. Dibujo o pasos numerados.  
3. Ejemplo mínimo (WordCount, join, métrica).  
4. Relación con el laboratorio (1 frase).

---

## 12. Parte 2: plan de ejecución (para no ahogarte)

### Fase A — Infra (manuales semana 15)
1. 3 VMs Ubuntu (1 master, 2 workers) con recursos suficientes.  
2. SSH sin clave entre nodos.  
3. Hadoop: NameNode en master, DataNodes en workers; `jps` debe mostrar procesos.  
4. Spark Standalone: Master en master, Workers en slaves; UI del Master.  
5. Misma versión que en clase.  
6. VM single-node (PC4) lista para contraste.

### Fase B — Datos
1. Elegir dataset **SALUD** en PNDA (único del grupo).  
2. Anotar: título, URL, institución, fecha de publicación, licencia.  
3. Buscar papers/informes que lo usen (Google Scholar / repositorios).  
4. Implementar scraping → Parquet HDFS.  
5. Registrar BD lógica + transforms ELT.

### Fase C — ML
1. Definir 2 problemas de **clasificación** (RF + KNN) con label derivado si hace falta.  
2. Definir 2 problemas con **campos decimales** ligados a MLP y SVM (documenta si el target es binario/continuo).  
3. Split train/test, seed fija.  
4. Tablas de métricas.  
5. Gráficos de pérdida.  
6. Correr **mismo código** en clúster y single-node; tabla comparativa.

### Fase D — Informe / presentación
Por cada ítem del PDF del final:
- Tipo de pregunta.  
- Pregunta de negocio sobre el dataset.  
- Solución + columnas usadas.  
- Interpretación.  
- Capturas.

Exposición ≤ **12 minutos** + demo en vivo del clúster y del nodo único.

---

## 13. Entregables (lista de control)

- [ ] Códigos Spark `.scala` + salidas  
- [ ] Informe (sección implementación + capturas de cada paso)  
- [ ] Presentación (plantilla del curso)  
- [ ] JSON de consultas SQL  
- [ ] Código scraping + Parquet en HDFS  
- [ ] Script Spark SQL de creación/carga/transformación  
- [ ] Gráficos de pérdida  
- [ ] Dataset referenciado  
- [ ] Demo en vivo del clúster  

---

## 14. Glosario rápido

| Término | Definición corta |
|---|---|
| Shuffle | Redistribución de datos entre nodos por clave |
| Lazy | No calcula hasta una acción |
| Lineage | Receta para recomputar un RDD si falla un nodo |
| Partition | Trozo de un RDD/DataFrame procesado en paralelo |
| Metastore | Catálogo de bases/tablas/esquemas |
| Parquet | Formato columnar comprimido |
| Speedup | \(T_1/T_p\) |
| F1 | Media armónica de precision y recall |
| RMSE | Raíz del error cuadrático medio |
| ELT | Cargar primero, transformar en el motor |

---

## 15. Fuentes confiables (bibliografía de estudio)

1. Dean, J. & Ghemawat, S. (2004). *MapReduce: Simplified Data Processing on Large Clusters*. OSDI.  
   https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/  
2. Apache Hadoop — HDFS Architecture.  
   https://hadoop.apache.org/docs/current/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html  
3. Apache Hadoop — MapReduce Tutorial.  
   https://hadoop.apache.org/docs/current/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html  
4. Apache Spark — RDD Programming Guide.  
   https://spark.apache.org/docs/latest/rdd-programming-guide.html  
5. Apache Spark — SQL, DataFrames and Datasets Guide.  
   https://spark.apache.org/docs/latest/sql-programming-guide.html  
6. Apache Spark — Hive Tables.  
   https://spark.apache.org/docs/latest/sql-data-sources-hive-tables.html  
7. Apache Spark — Classification and regression (MLlib).  
   https://spark.apache.org/docs/latest/ml-classification-regression.html  
8. Apache Spark — Evaluation Metrics.  
   https://spark.apache.org/docs/latest/mllib-evaluation-metrics.html  
9. Apache Spark — Cluster Mode Overview.  
   https://spark.apache.org/docs/latest/cluster-overview.html  
10. Manuales y versiones de la **semana 15** del aula virtual (obligatorios para la práctica).  
11. Plataforma Nacional de Datos Abiertos — https://www.datosabiertos.gob.pe  

---

## 16. Plan de estudio sugerido (si tienes varias sesiones)

| Sesión | Enfoque | Producto |
|---|---|---|
| 1 | MapReduce + HDFS | 1 hoja manuscrita con diagramas |
| 2 | Spark RDD + shuffle + cluster | Explicar 3.c de PC3 en voz alta sin mirar código |
| 3 | Spark SQL + Metastore + Parquet + ELT | Diagrama ELT del final |
| 4 | Métricas + MLP/SVM/RF/KNN | Fórmulas + cuándo usar cada modelo |
| 5 | Speedup + qué medir | Tabla vacía lista para llenar en labs |
| 6 | Simulacro Parte 1 | 6 preguntas a mano en 40–50 min |
| 7+ | Implementación Parte 2 | Seguir sección 12 |

---

## 17. Errores típicos (evítalos)

1. Confundir NameNode (metadatos) con DataNode (bloques).  
2. Dec que una transformación “ya corrió” sin acción.  
3. Usar `groupByKey` cuando bastaba `reduceByKey`.  
4. Llamar “ELT” a un ETL clásico (transformar antes de subir a HDFS).  
5. Reportar solo Accuracy en clases desbalanceadas.  
6. Comparar clúster vs nodo con datasets/códigos distintos.  
7. Elegir dataset de salud ya usado por otro grupo.  
8. Exposición > 12 minutos.  
9. No mostrar el clúster en vivo.  
10. Afirmar que Spark trae KNN listo en `spark.ml` sin matizar.

---

*Documento generado para estudio del Examen Final CC531 A 2026-2 a partir de `Finalcc531_262.pdf` y documentación oficial Apache / paper MapReduce. Ajusta versiones exactas a las del aula.*
