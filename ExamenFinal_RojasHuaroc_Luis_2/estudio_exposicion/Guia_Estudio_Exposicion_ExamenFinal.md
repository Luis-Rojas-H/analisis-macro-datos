# Guía de estudio y exposición — Examen Final CC531

**Proyecto:** Egresos hospitalarios del INEN  
**Integrantes:** Luis Antonio Rojas Huaroc · Breiner Catalino Morales  
**Curso:** CC531 A — Análisis en Macrodatos 2026-2  
**Carpeta a presentar:** `ExamenFinal_RojasHuaroc_Luis_2`  
**Entregables del grupo:** clúster Spark+HDFS, Hive Metastore, Web Scraping PNDA, ELT, 4 consultas ML (+ 3.5 regresión continua), informe, presentación ≤12 min, demo en vivo  

> **Actualización Luis_2:** además de MLP/SVM/RF/KNN, el trabajo incluye **3.5 RandomForestRegressor** (RMSE/MSE/MAE/R²), **baseline de mayoría**, **matrices de confusión**, **columna speedup** y JSON SQL del ELT. Memoriza esos números (abajo).

---

## Cómo usar esta guía

1. Lee un bloque (15–25 min) y **repítelo en voz alta** como si estuvieras ante el profesor.
2. Cada sección cierra con **“Dominio del tema”**: frases listas para decir cuando pregunten.
3. Memoriza el **glosario de siglas** (sección 2): si te preguntan “¿qué es YARN?”, responde definición + rol en *tu* clúster.
4. Practica el **guion de 12 minutos** (sección 12) con cronómetro.
5. Antes de la demo: revisa el checklist del `Guion_Demo_EnVivo.md` (VMs encendidas, 69 190 filas en `saludfinal.egresos_clean`).

**Regla de oro en la exposición:** no digas “el modelo es bueno” sin **línea base**. No digas “el clúster es más rápido” si tus tablas muestran lo contrario: **explica el porqué** (costo fijo de YARN vs dataset chico).

---

## ★ Parte 1 — Ensayo con el examen del ciclo anterior (2026-1)

> Fuente: `Examen Final 2026-1-p1 (1).pdf`. Desarrollo completo + figuras en  
> `estudio_final/Guia_Estudio_Examen_Final_CC531.md` (sección **PRIORIDAD MÁXIMA**) y en el PDF tablet.

En 2026-1 la Parte 1 pidió **graficar y describir** estas seis:

1. **Interfaz Spark SQL** — SparkSession, DataFrame/`spark.sql`, Catalog/Metastore, Catalyst, Data Sources, Tungsten.  
2. **Michelangelo (Uber)** — HDFS/Kafka/Cassandra → Spark/Samza → MLLib/XGBoost/TF → manage→train→evaluate→deploy→predict→monitor.  
3. **Limitaciones MapReduce → solución Spark** — disco/iterativo/latencia vs DAG en memoria + cache + APIs unificadas.  
4. **Spark + transmisión** — Kafka/fuentes → Structured Streaming / micro-lotes → sinks + checkpoint.  
5. **Interfaz de programación Spark** — RDD/DF, lazy vs acción, Driver/Executors, particiones, shuffle, linaje.  
6. **Cómo procesa Streaming** — micro-lotes, ventanas, sink, checkpoint, mismos operators que batch.

**Ensayo:** 6 hojas en blanco, ≤8 min cada una, solo dibujo + bullets. Luego corrige con la guía de `estudio_final`.

---

## 1. Mapa del examen (qué debes demostrar)

El examen une **teoría** y **proyecto**. Tu proyecto cubre la Parte 2; la teoría reforzada con el examen 2026-1 está en `estudio_final/Guia_Estudio_Examen_Final_CC531.md`.

| Pieza | Qué es en una frase | Evidencia que muestras |
|---|---|---|
| Clúster Spark + HDFS | 1 maestro + 2 workers; Spark corre sobre YARN usando HDFS | `jps`, `hdfs dfsadmin -report`, `yarn node -list` |
| Hive Metastore | Catálogo de bases/tablas para Spark SQL | `SHOW DATABASES` → `saludfinal` |
| Web Scraping | Programa baja el CSV solo desde PNDA → HDFS | Log `WEB_SCRAPING_OK`, 8 944 098 bytes, 69 190 filas |
| ELT | Load + Transform *dentro* de Spark SQL | Tablas `egresos_raw` → `egresos_clean` |
| ML (4 consultas) | MLP, SVM, RF, KNN propios | JSON/métricas idénticas clúster vs nodo |
| Comparación | Mismos resultados; tiempos distintos | Tabla de segundos; speedup &lt; 1 |

```text
PNDA (CKAN) ──scraping──► HDFS (CSV + Parquet)
                              │
                              ▼
                    Hive Metastore + Spark SQL
                         (saludfinal)
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
        egresos_raw                     egresos_clean
        (Load)                          (+estancia_dias,
                                         +departamento)
                                              │
                              ┌───────────────┴───────────────┐
                              ▼                               ▼
                    Estancia (3 clases)                 Sexo (2 clases)
                    MLP · SVM/OneVsRest                 RF · KNN (k=5)
```

![Flujo ELT del proyecto](figs/expo_elt_inen.jpg)

---

## 2. Glosario de siglas y abreviaturas (obligatorio)

Lee cada una en voz alta: **sigla → expansión → qué hace en este trabajo**.

| Sigla | Expansión | Definición clara | En *este* proyecto |
|---|---|---|---|
| **CC531** | Código del curso Análisis en Macrodatos | Curso de big data en UNI | Examen Final |
| **INEN** | Instituto Nacional de Enfermedades Neoplásicas | Hospital especializado en cáncer (neoplasias) | Dueño del dataset de egresos |
| **PNDA** | Plataforma Nacional de Datos Abiertos | Portal peruano de datasets públicos | Fuente del CSV |
| **CKAN** | Comprehensive Knowledge Archive Network | Software de catálogos de datos abiertos | API `/api/3/action/package_show` |
| **API** | Application Programming Interface | Interfaz para consultar un sistema por HTTP | Descubre la URL del CSV |
| **HTTP** | HyperText Transfer Protocol | Protocolo de descarga web | `HttpURLConnection` baja el CSV |
| **CSV** | Comma-Separated Values | Texto tabular separado por comas | Formato crudo del dataset |
| **URL** | Uniform Resource Locator | Dirección del recurso | URL del CSV en datosabiertos.gob.pe |
| **HDFS** | Hadoop Distributed File System | Sistema de archivos distribuido de Hadoop | Guarda CSV/Parquet; réplica factor 2 |
| **YARN** | Yet Another Resource Negotiator | Gestor de recursos/contenedores de Hadoop | Lanza ejecutores Spark en el clúster |
| **JVM** | Java Virtual Machine | Proceso donde corre Java/Scala/Spark | Cada executor es una JVM |
| **VM** | Virtual Machine | Máquina virtual (VirtualBox) | master / worker1 / worker2 |
| **IP** | Internet Protocol (dirección) | Identificador en la red | `.10` master, `.11` y `.12` workers |
| **SSH** | Secure Shell | Acceso remoto a la VM | `ssh hadoop@192.168.56.10` |
| **NameNode** | (demonio HDFS) | Maestro del sistema de archivos: metadatos | Corre en master, puerto 9000 |
| **DataNode** | (demonio HDFS) | Guarda bloques de datos | worker1 y worker2, puerto 9866 |
| **ResourceManager** | (demonio YARN) | Asigna contenedores a aplicaciones | Corre en master |
| **NodeManager** | (demonio YARN) | Ejecuta contenedores en un nodo | worker1 y worker2 |
| **Spark** | Apache Spark | Motor de cómputo en memoria/distribuido | Versión 3.5.8 sobre YARN |
| **RDD** | Resilient Distributed Dataset | Abstracción clásica de Spark (inmutable, lazy) | Base conceptual; aquí usamos DataFrame |
| **DataFrame** | (Spark SQL) | Tabla distribuida con esquema | Lectura CSV → Parquet → SQL/ML |
| **SQL** | Structured Query Language | Lenguaje de consultas | `CREATE TABLE`, `SELECT` en ELT |
| **Hive** | Apache Hive | Capa SQL histórica sobre Hadoop | Spark usa sus clases de Metastore |
| **Metastore** | Almacén de metadatos | Catálogo: nombres de BD, tablas, rutas | Derby embebido + warehouse en HDFS |
| **Derby** | Apache Derby | Base SQL embebida liviana | Guarda solo *metadatos* locales |
| **JDBC** | Java Database Connectivity | URL de conexión a BD | `jdbc:derby:;databaseName=...` |
| **Parquet** | (formato columnar) | Formato binario columnar eficiente | `egresos_hospitalarios.parquet` |
| **ELT** | Extract–Load–Transform | Extraer → cargar crudo → transformar en el motor | Scraping → raw → clean en Spark |
| **ETL** | Extract–Transform–Load | Extraer → transformar → cargar limpio | Contraste pedagógico (no es nuestro flujo) |
| **ML** | Machine Learning | Aprendizaje automático | 4 consultas MLlib |
| **MLlib** | Machine Learning library (Spark) | Biblioteca de ML de Spark | MLP, LinearSVC, RandomForest |
| **MLP** | Multilayer Perceptron | Red neuronal feed-forward multicapa | Consulta 3.1 (estancia en 3 clases) |
| **SVM** | Support Vector Machine | Clasificador por hiperplano de máximo margen | Consulta 3.2 vía LinearSVC |
| **LinearSVC** | Linear Support Vector Classifier | SVM lineal binaria en MLlib | Solo 2 clases; por eso OneVsRest |
| **OvR / OneVsRest** | One-versus-Rest | Un clasificador binario por cada clase | Extiende SVM a 3 clases de estancia |
| **RF** | Random Forest | Ensamble de árboles de decisión | Consulta 3.3 (sexo) |
| **KNN** | K-Nearest Neighbors | Clasifica por voto de los *k* vecinos más cercanos | Consulta 3.4 (implementación propia) |
| **F1** | F1-score | Media armónica de precisión y recall | Métrica reportada en las 4 consultas |
| **RMSE** | Root Mean Square Error | Raíz del error cuadrático medio (regresión) | Teoría; aquí discretizamos a clasificación |
| **MSE** | Mean Squared Error | Error cuadrático medio | Teoría de regresión |
| **MAE** | Mean Absolute Error | Error absoluto medio | Teoría de regresión |
| **R²** | Coefficient of determination | Varianza explicada por el modelo | Teoría de regresión |
| **OOM** | Out Of Memory | El SO mata procesos por falta de RAM | Motivo de muestrear 30 % y bajar hiperparámetros |
| **tmpfs** | temporary file system | “Disco” en RAM (`/tmp`) | Causó “Disk quota exceeded” en YARN |
| **LBFGS** | Limited-memory Broyden–Fletcher–Goldfarb–Shanno | Optimizador del MLP | `objectiveHistory` de 1.111 → 1.061 |
| **UUID** | Universally Unique Identifier | Identificador único de fila/recurso | Columna del CSV |
| **UBIGEO** | Código de ubicación geográfica (Perú) | Código de lugar de residencia | Columna del CSV |
| **LTS** | Long Term Support | Versión de Ubuntu con soporte largo | Ubuntu 26.04.1 LTS en las VMs |
| **RAM** | Random Access Memory | Memoria principal | 1.6 GB por VM (cuello de botella) |
| **CPU** | Central Processing Unit | Procesador | Se monitorea con `top` / `htop` |
| **PDF / TeX** | Portable Document Format / LaTeX | Informe y slides | `Informe_Final.pdf`, `Presentacion_Final.pdf` |

### Definiciones cortas que suelen preguntar

- **Egreso hospitalario:** alta del paciente (sale del hospital). Cada fila ≈ un episodio de hospitalización, no necesariamente un paciente distinto.
- **Estancia:** días entre ingreso y egreso → `estancia_dias`.
- **Warehouse (Spark SQL):** directorio HDFS donde viven los datos de tablas gestionadas (`spark.sql.warehouse.dir`).
- **Driver:** proceso que orquesta el job Spark (aquí, en el master en modo `client`).
- **Executor:** proceso worker que ejecuta tareas y guarda datos en memoria/disco.
- **Lazy evaluation:** Spark no ejecuta transformaciones hasta una *acción* (`show`, `count`, `write`, `fit`).
- **Shuffle:** redistribución de datos por la red al agrupar/unir por clave (caro).
- **Speedup:** \(S = T_{\text{nodo}} / T_{\text{clúster}}\). Si \(S &lt; 1\), el clúster fue **más lento**.

---

## 3. El dataset (INEN) — dominio total

### Qué es

- **Nombre:** Listado de egresos hospitalarios Enero 2022 – Noviembre 2026  
- **Organización:** INEN  
- **Categoría PNDA:** Salud  
- **Licencia:** Open Data Commons Attribution License  
- **Publicado:** 2024-06-26 · **Última modificación usada:** 2026-12-03  
- **Tamaño:** **69 190** filas · **10** columnas · ~**8.94 MB** (8 944 098 bytes)

### Columnas del CSV crudo

`Nº`, `UUID`, `HISTORIA`, `SEXO`, `EDAD`, `FECHA_INGRESO`, `FECHA_EGRESO`, `UBIGEO_LUGAR_RESIDENCIA`, `LUGAR_RESIDENCIA`, `FECHA_CORTE`

### Columnas derivadas (ELT)

| Columna | Cómo se obtiene | Rango / tip |
|---|---|---|
| `estancia_dias` | días entre ingreso y egreso | 0 … 731; promedio **7.88** |
| `departamento` | primer token de `LUGAR_RESIDENCIA` (`DEP-PROV-DIST`) | p.ej. LIMA (39 055) |

**Ejemplo de fila (memorizar para la expo):**

```text
SEXO=FEMENINO, EDAD=95
FECHA_INGRESO=20230105, FECHA_EGRESO=20230112  →  estancia_dias = 7
LUGAR_RESIDENCIA=" LIMA-HUAURA-HUACHO"         →  departamento = LIMA
```

### Calidad de datos (cierra el hueco “¿limpiaron algo?”)

1. **222 filas** con ingreso antes de ene-2022: no es error; el filtro público es por *fecha de egreso*. Se documentó, **no se eliminó**.
2. **14 889 filas** comparten `HISTORIA` (reingresos): cuidado con filtrar train/test por paciente si se pediera (aquí el split es aleatorio sobre episodios).
3. Algunas filas con comas mal escapadas en `LUGAR_RESIDENCIA` → `SEXO`/`departamento` nulos → se filtraron en ML con `WHERE ... IS NOT NULL`.

### Por qué este dataset

No fue usado en evaluaciones previas del curso ni por otro grupo (verificado en la hoja de temas). Es Salud + reciente + tamaño manejable en VMs de 1.6 GB.

**Dominio del tema:** “Trabajamos egresos del INEN: 69 190 episodios. Calculamos estancia y departamento en el ELT. La estancia media es ~8 días; Lima concentra la mayoría de residencias.”

---

## 4. Clúster Spark + HDFS — arquitectura

![Topología del clúster](figs/expo_cluster.jpg)

| Nodo | IP | Roles |
|---|---|---|
| **master** | 192.168.56.10 | NameNode HDFS (9000), ResourceManager YARN, cliente Spark (`spark-shell`), Hive Metastore (Derby) |
| **worker1** | 192.168.56.11 | DataNode, NodeManager, executor Spark |
| **worker2** | 192.168.56.12 | DataNode, NodeManager, executor Spark (también se usa como **nodo único** `local[2]`) |

**Stack:** Ubuntu 26.04.1 LTS · VirtualBox red solo-anfitrión `192.168.56.0/24` · Hadoop **3.3.6** · Java **11** · Spark **3.5.8** · usuario `hadoop`.

### Configuración clave (`spark-defaults.conf`)

```text
spark.master                     yarn
spark.submit.deployMode          client
spark.eventLog.dir               hdfs://master:9000/spark-logs
spark.sql.warehouse.dir          hdfs://master:9000/user/hive/warehouse
spark.executor.memory            512m
spark.executor.instances         1
```

### Problema real que debes saber explicar (muestra dominio)

YARN usaba `/tmp` (**tmpfs** ~822 MB en RAM). Al llenarse: *Disk quota exceeded*.  
**Solución:** `yarn.nodemanager.local-dirs` → disco real  
`/home/hadoop/hadoop_data/yarn-nm-local`.  
Además: `spark.yarn.archive` sube jars una vez (~300 MB) para no re-subirlos en cada job.

### VM de un solo nodo

En **worker2**: se detienen DataNode/NodeManager (liberar RAM); Spark con `--master local[2]`; Metastore y warehouse **separados** (`warehouse_nodo1`) para no chocar con tablas del clúster. HDFS sigue siendo el mismo clúster; cambia solo el **cómputo**.

**Comandos de salud (memorizar):**

```bash
jps
hdfs dfsadmin -report   # Live datanodes (2)
yarn node -list         # 2 RUNNING
```

**Dominio del tema:** “Spark no reemplaza HDFS: lee/escribe en HDFS. YARN reparte CPU/RAM. En labs chicos el overhead de YARN puede superar el beneficio del paralelismo.”

---

## 5. Hive Metastore — investigación resuelta

### Definición

El **Hive Metastore** es el **catálogo**: guarda nombres de bases de datos, tablas, columnas y la **ruta** donde están los archivos.  
Los **datos** viven en HDFS; los **metadatos** aquí viven en **Derby embebido** en el nodo del driver.

### Por qué Derby y no un servicio Hive completo

- Spark 3.5.8 ya trae clases Hive 2.3.9 → `enableHiveSupport()` sin instalar Hive aparte.
- Dos personas trabajando en secuencia; RAM muy limitada → Derby es suficiente y liviano.

### Configuración conceptual (`hive-site.xml`)

```xml
javax.jdo.option.ConnectionURL =
  jdbc:derby:;databaseName=/home/hadoop/metastore_db;create=true
```

### Verificación

```scala
spark.sql("CREATE DATABASE IF NOT EXISTS saludfinal")
spark.sql("SHOW DATABASES").show()
// default | saludfinal
```

**Frase anti-confusión:** “Derby no guarda las 69 190 filas; guarda el *mapa*. Las filas están en Parquet en HDFS bajo el warehouse.”

**Dominio del tema:** “Sin Metastore solo tienes archivos. Con Metastore tienes `saludfinal.egresos_clean` como tabla SQL real reutilizable por todo el pipeline.”

---

## 6. Web Scraping automatizado

### Qué exige el enunciado

Identificar, extraer y cargar el dataset **desde la PNDA**, **sin** descargar el CSV a mano.

### Pipeline (4 pasos)

1. **API CKAN** `package_show` → URL del recurso CSV más reciente.  
2. Si la API falla (firewall): **fallback** a URL conocida del recurso (documentado en código).  
3. Descarga HTTP desde el **driver** → escribe en  
   `hdfs:///raw/salud/egresos_hospitalarios.csv`  
4. `spark.read.csv` → escribe Parquet  
   `hdfs:///raw/salud/egresos_hospitalarios.parquet`

### Evidencia real (decirla tal cual)

```text
No se pudo consultar la API de CKAN (null), uso la URL de respaldo conocida.
Descargados 8944098 bytes a hdfs:///raw/salud/egresos_hospitalarios.csv
Filas leidas del CSV extraido: 69190
WEB_SCRAPING_OK
```

**Dominio del tema:** “El scraping es automático: el programa resuelve la URL y escribe a HDFS. El fallback no es trampa: es resiliencia documentada cuando CKAN no responde.”

---

## 7. ELT vs ETL (no te equivoques en la oral)

| | **ETL** | **ELT** (este proyecto) |
|---|---|---|
| Orden | Extract → **Transform** → Load | Extract → **Load** → Transform |
| Dónde se transforma | Fuera / antes del almacén | **Dentro** del motor (Spark SQL) |
| Ventaja aquí | — | Reutilizas SQL, Metastore y HDFS; el crudo queda auditado |

### Load

```sql
CREATE TABLE egresos_raw
USING PARQUET
LOCATION 'hdfs:///raw/salud/egresos_hospitalarios.parquet'
```

No se “mueven” bytes: se **registra** el esquema en el catálogo.

### Transform

`CREATE TABLE egresos_clean AS SELECT ...`  
→ limpia fechas nulas, calcula `estancia_dias` y `departamento`.  
Resultado: **69 190** filas (igual que raw en la corrida documentada).

**Dominio del tema:** “Extract es el scraping. Load publica `egresos_raw`. Transform materializa `egresos_clean` con las features del ML.”

---

## 8. Machine Learning — las 4 consultas

### Decisiones de diseño (cierran huecos del enunciado)

Spark MLlib **no** trae:

- `MultilayerPerceptronRegressor` ni SVM de **regresión** → se discretizó `estancia_dias` en **3 cuantiles** (bajo/medio/alto) y se usó **clasificación**.
- Clasificador **KNN** → se implementó con `crossJoin` + distancia euclídea + `Window` y voto de **k=5**.

**Muestra:** 30 % del limpio → **20 829** filas (misma muestra y semilla en clúster y nodo único).  
Motivo: RAM 1.6 GB / evitar OOM.

![Cómo leer métricas vs línea base](figs/expo_lectura_metricas.jpg)

---

### 3.1 — Multilayer Perceptron (rango de estancia)

**Pregunta de negocio:** ¿edad, sexo y departamento predicen si la estancia será corta, media o larga?

| Ítem | Valor |
|---|---|
| Features | edad, SEXO (one-hot), departamento top-5+OTRO → **7** |
| Capas | `[7, 4, 3]` · 20 iteraciones |
| Accuracy | **0.3948** |
| F1 | **0.3202** |
| Precisión | 0.2860 |
| Recall | 0.3948 |

**Interpretación (dominio):** apenas sobre el azar (~33 % en 3 clases). La estancia depende sobre todo de la **condición clínica**, que **no está** en el dataset. Edad/sexo/depto tienen poca señal.

**Pérdida LBFGS:** ~1.111 → ~1.061 (desciende poco → modelo no “aprende” gran estructura).

---

### 3.2 — SVM / OneVsRest (misma etiqueta)

| Ítem | Valor |
|---|---|
| Técnica | `LinearSVC` + `OneVsRest` (3 binarios) |
| Accuracy | **0.3872** |
| F1 | **0.3353** |

**Interpretación:** casi igual que MLP → el límite es la **señal en los datos**, no “elegí mal el algoritmo”.

---

### 3.3 — Random Forest (sexo)

**Pregunta:** ¿edad + estancia + departamento predicen el sexo?

| Ítem | Valor |
|---|---|
| Modelo | 15 árboles, profundidad máx. 5 |
| Accuracy | **0.6267** |
| F1 | **0.5470** |

**Línea base crítica:** ~**61 %** de la clase mayoritaria (**FEMENINO**).  
RF está ~**2 puntos** por encima → ganancia **modesta**, no un “éxito espectacular”. Decirlo así te da credibilidad.

---

### 3.4 — KNN propio (sexo)

| Ítem | Valor |
|---|---|
| k | 5 |
| Escala práctica | 60 test × 4 166 train (crossJoin viable) |
| Accuracy | **0.6000** |
| F1 | **0.5835** |

Cerca de RF; F1 un poco más balanceado. Es una implementación **didáctica**, no producción a escala.

---

### Tabla resumen (memorizar) — versión Luis_2

| Consulta | Tarea | Métricas | Lectura honesta |
|---|---|---|---|
| 3.1 MLP | Estancia 3 clases | Acc **0.3948** · F1 0.3202 | ≈ azar 33 %; **recall clase 2 (alta) = 0.0** (nunca la predice) |
| 3.2 SVM | Estancia 3 clases | Acc **0.3872** · F1 0.3353 | Similar; sí predice a veces la clase alta |
| 3.3 RF | Sexo | Acc **0.6267** · F1 0.5470 | Baseline mayoría **60.81 %** → lift ≈**1.9** pts; recall MASCULINO ≈**13.9 %** |
| 3.4 KNN | Sexo | Acc **0.6000** · F1 0.5835 | n_test=**60** (no comparar 1:1 con RF n≈4083) |
| **3.5 RF Regressor** | Estancia continua | **RMSE 14.24** · MSE 202.77 · **MAE 7.74** · **R² 0.149** | Media test≈8.12; std≈**15.44** (RMSE si predijeras siempre la media) → mejora chica |

**Métricas de clasificación idénticas clúster ↔ nodo único** (misma muestra + semilla). Lo que cambia es el **tiempo**.  
**3.5:** métricas calculadas offline (sklearn) con el mismo preprocesamiento; el `.scala` `ML_Regresion_Continua_Estancia.scala` está listo para Spark — ideal correrlo en el clúster antes de la expo.

**Dominio del tema:** “No sobrevendemos accuracy. Contra baseline y matrices. Para regresión: R²≈0.15 y RMSE cerca de la desviación estándar → demografía explica poco la estancia.”

---

## 9. Métricas — definiciones para la hoja y la oral

Sea una clase positiva (o, en multiclase, promedios ponderados/micro según el evaluador de Spark):

- **Accuracy** = aciertos / total  
- **Precision** = VP / (VP + FP) → “de lo que predije positivo, ¿cuánto era correcto?”  
- **Recall** = VP / (VP + FN) → “de todos los positivos reales, ¿cuántos encontré?”  
- **F1** = \(2 \cdot \frac{P\cdot R}{P+R}\)

**Regresión (teoría del curso; saber aunque aquí clasificamos):**

- **MSE** = media de errores al cuadrado  
- **RMSE** = \(\sqrt{\mathrm{MSE}}\) (mismas unidades que \(y\))  
- **MAE** = media de \(|y-\hat y|\)  
- **R²** = 1 − SS_res/SS_tot (1 = perfecto; 0 ≈ predecir la media)

---

## 10. Comparación clúster vs nodo único

### Tiempos reales (segundos)

| Tarea | Clúster | Nodo único | ¿Quién gana? |
|---|---:|---:|---|
| Web Scraping | 259 | 186 | Nodo único |
| ELT | 387 | 186 | Nodo único |
| ML MLP+SVM | 726 | 352 | Nodo único |
| ML RF+KNN | 633 | 306 | Nodo único |

### Speedup (definición única en Luis_2)

\[
S = \frac{T_{\text{nodo}}}{T_{\text{clúster}}}
\]

Valores reales ≈ **0.48× – 0.72×** (siempre **&lt; 1**) en las cuatro tareas medidas.

### Por qué el clúster pierde aquí (respuesta de 20 segundos)

1. Dataset ~9 MB / muestras ML ~21 k filas → **poco trabajo útil por nodo**.  
2. Costo fijo: negociar contenedores YARN, arrancar JVMs, red entre 3 VMs **en el mismo PC físico**.  
3. RAM 1.6 GB → thrashing / riesgo OOM.  

**Cuándo se invertiría:** cientos de GB, más nodos, más RAM → el paralelismo supera el overhead.

**Dominio del tema:** “El resultado ‘nodo más rápido’ no es fracaso: es la lección correcta de sistemas distribuidos a pequeña escala.”

---

## 11. Teoría rápida asociada (para la Parte 1 / preguntas puente)

### MapReduce

- **Map:** (k1,v1) → lista(k2,v2)  
- **Shuffle/Sort:** agrupa por clave (red)  
- **Reduce:** (k2, lista v2) → salida  
- **Combiner:** mini-reduce local (opcional)  
En Spark: `map`/`flatMap` ≈ Map; `reduceByKey` ≈ Reduce con combine.

### HDFS

- Bloques + réplicas; NameNode = metadatos; DataNode = bloques.  
- Cliente habla con NameNode y escribe a DataNodes.

### Spark

- **Transformaciones** lazy; **acciones** disparan el DAG.  
- Preferir `reduceByKey` a `groupByKey`.  
- DataFrame/Spark SQL = optimizador Catalyst + ejecución Tungsten.

---

## 12. Guion de exposición (12 minutos)

| Min | Qué haces | Qué dices (núcleo) |
|---|---|---|
| 0–1 | `jps` + HDFS + YARN | “Clúster real: master NameNode+RM; 2 DataNodes/NodeManagers.” |
| 1–4 | Lanzas scraping en vivo | Mientras corre: dataset INEN, 69 190, por qué Salud, CKAN+fallback. |
| 4–6 | `SHOW DATABASES` + `SELECT` clean | “Metastore + ELT: raw→clean, estancia y departamento.” |
| 6–9 | Tabla ML + interpretación | “Estancia ~0.39 (poca señal clínica). Sexo RF 0.63 vs baseline 0.61. KNN propio.” |
| 9–11 | Tabla tiempos | “Speedup &lt; 1: overhead YARN &gt; beneficio; en big data se invierte.” |
| 11–12 | Cierre | “Pipeline completo reproducible; métricas iguales; tiempos distintos.” |

**Si piden ML en vivo:** RF en `local[2]` en worker2 (~5 min), no el pipeline entero.

**No improvisar números:** accuracy y tiempos de las tablas de arriba.

---

## 13. Banco de preguntas difíciles (con respuesta modelo)

**P: ¿Por qué no usaron regresión para estancia si es decimal?**  
R: MLlib no ofrece MLP/SVM regressor. Discretizamos en 3 cuantiles y clasificamos; es la derivación que pide el enunciado.

**P: ¿El accuracy 0.39 no es malo?**  
R: Es casi azar; lo reportamos así. Muestra que demografía no basta para predecir estancia oncológica/hospitalaria.

**P: ¿RF 62 % es bueno?**  
R: Solo ~2 puntos sobre la clase mayoritaria (~61 %). Es un lift pequeño; no lo vendemos como breakthrough.

**P: ¿Por qué KNN solo 60 filas de test?**  
R: `crossJoin` es O(n·m); en VMs de 1.6 GB hay que acotar. Misma lógica en clúster y nodo.

**P: ¿Falló el scraping si usaron URL de respaldo?**  
R: No: el flujo automático incluye fallback documentado; bytes y filas coinciden con el archivo oficial.

**P: ¿Dónde está Hive “de verdad”?**  
R: Metastore Derby embebido + warehouse HDFS. No corremos un HiveServer2 aparte por RAM.

**P: ¿Por qué métricas iguales en clúster y nodo?**  
R: Misma muestra, mismos hiperparámetros, misma semilla. Cambia el runtime, no el aprendizaje.

**P: ¿Qué es exactamente ELT aquí?**  
R: Extract=scraping; Load=`egresos_raw`; Transform=`egresos_clean` con SQL.

---

## 14. Checklist pre-exposición (sí/no)

- [ ] 3 VMs encendidas; SSH responde  
- [ ] `Live datanodes (2)` y 2 nodos YARN RUNNING  
- [ ] `saludfinal.egresos_clean` tiene **69190**  
- [ ] Script de scraping listo para `-i`  
- [ ] Diapositivas con tabla ML y tabla tiempos  
- [ ] Frases de línea base y de speedup &lt; 1 ensayadas  
- [ ] Informe PDF a mano por si piden detalle  

---

## 15. Autoevaluación (sin mirar)

1. Expande: HDFS, YARN, ELT, MLP, SVM, KNN, PNDA, CKAN, INEN.  
2. Dibuja master vs workers con demonios.  
3. Diferencia Metastore vs warehouse.  
4. Escribe el ejemplo de la paciente de 95 años → estancia 7, depto LIMA.  
5. Recita las 4 accuracies y la baseline de sexo.  
6. Explica por qué \(S&lt;1\) sin leer la guía.  
7. Di en 30 s qué problema resolviste con `yarn.nodemanager.local-dirs`.

Si fallas una, vuelve a esa sección y **ciérrala en voz alta**.

---

## 16. Archivos del proyecto (mapa mental)

| Ruta | Rol |
|---|---|
| `scala/WebScrapingPNDA.scala` | Extract a HDFS |
| `sparksql/ELT_CargaYTransformacion.scala` | Load + Transform |
| `db/ELT_saludfinal.sql` | SQL de referencia |
| `ml/ML_Regresion_MLP_SVM.scala` | 3.1 y 3.2 |
| `ml/ML_Clasificacion_RF_KNN.scala` | 3.3 y 3.4 |
| `resultados/*.json` | Predicciones/evidencia |
| `informe/Informe_Final.pdf` | Documento formal |
| `presentacion/Presentacion_Final.pdf` | Slides ≤12 min |
| `Guion_Demo_EnVivo.md` | Comandos de demo |

---

## Cierre — mensaje único para recordar

> Construimos un **pipeline real** Salud→PNDA→HDFS→Hive/Spark SQL→MLlib.  
> Los números no son perfectos: **la estancia casi no se predice** con demografía; el **sexo apenas supera la mayoría**.  
> El **nodo único fue más rápido** porque el dato es chico frente al costo de YARN.  
> Eso no es una debilidad del informe: es **dominio del tema**.

---

*Guía generada para estudio y exposición del Examen Final — ExamenFinal_RojasHuaroc_Luis.*
