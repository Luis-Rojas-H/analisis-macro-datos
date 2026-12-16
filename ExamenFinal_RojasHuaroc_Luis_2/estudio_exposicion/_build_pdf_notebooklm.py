# -*- coding: utf-8 -*-
"""
PDF densísimo para subir a NotebookLM (o similar):
fuente única con TODO el contenido del Examen Final INEN
para generar Audio Overview / Video de estudio.
"""
from pathlib import Path
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Fuente_NotebookLM_ExamenFinal_INEN.pdf"
ACCENT = (122, 31, 43)

# Bloques largos: cada uno es una seccion completa (maxima densidad textual)
BLOCKS = [
    (
        "INSTRUCCIONES PARA EL SISTEMA GENERADOR (AUDIO Y VIDEO)",
        [
            "Este documento es la UNICA fuente de verdad del Examen Final del curso CC531 A",
            "Analisis en Macrodatos, Universidad Nacional de Ingenieria, ciclo 2026-2.",
            "Proyecto: Egresos hospitalarios del Instituto Nacional de Enfermedades Neoplasicas (INEN).",
            "Autores: Luis Antonio Rojas Huaroc y Breiner Catalino Morales.",
            "",
            "REGLAS OBLIGATORIAS PARA CUALQUIER AUDIO O VIDEO GENERADO A PARTIR DE ESTE PDF:",
            "1) Hablar SIEMPRE en espanol claro, tono didactico de estudio universitario, no infantil.",
            "2) La PRIMERA vez que digas una sigla, expandirla completa y luego puedes abreviar.",
            "   Ejemplo: «HDFS, Hadoop Distributed File System, el sistema de archivos distribuido…».",
            "3) NO inventar metricas, tiempos, IPs, versiones ni conclusiones que no esten aqui.",
            "4) NO decir que el modelo es «excelente» ni que el cluster «siempre es mas rapido».",
            "5) SIEMPRE mencionar linea base al hablar de Accuracy de sexo (~61 por ciento femenino).",
            "6) SIEMPRE explicar por que el nodo unico fue mas rapido (speedup menor que 1).",
            "7) Incluir el ejemplo concreto: paciente femenino 95 anos, estancia 7 dias, departamento LIMA.",
            "8) Cerrar con un resumen de 5 puntos memorizables para el examen oral.",
            "9) Incluir un bloque de teoria Parte 1 basado en el examen del ciclo 2026-1",
            "   (Spark SQL, Michelangelo, MapReduce vs Spark, Streaming, interfaz Spark).",
        ],
    ),
    (
        "TEORIA PRIORITARIA — EXAMEN CICLO ANTERIOR 2026-1 (6 PREGUNTAS)",
        [
            "En el Examen Final 2026-1 Parte 1 pidieron graficar y describir seis temas.",
            "Usar este bloque para estudiar la hoja de teoria aunque el ciclo actual sea 2026-2.",
            "",
            "Pregunta 1 Spark SQL: SparkSession; API DataFrame y spark.sql; Catalog o Hive Metastore;",
            "Catalyst Optimizer; Tungsten; Data Sources Parquet JDBC Hive CSV.",
            "",
            "Pregunta 2 Michelangelo Uber: plataforma ML de punta a punta.",
            "Datos HDFS Kafka Cassandra; computo Spark y Samza; modelos MLLib XGBoost TensorFlow;",
            "ciclo gestionar entrenar evaluar desplegar predecir monitorear; online vs offline.",
            "",
            "Pregunta 3 MapReduce vs Spark: MapReduce escribe a disco, malo iterativo, latencia alta.",
            "Spark usa DAG en memoria, cache, APIs unificadas, linaje, interactivo.",
            "",
            "Pregunta 4 Integracion streaming: fuentes Kafka socket archivos → motor Spark → sinks;",
            "checkpoint en HDFS; Structured Streaming como tabla infinita.",
            "",
            "Pregunta 5 Interfaz Spark: RDD DataFrame Dataset; transformaciones lazy vs acciones;",
            "Driver y Executors; particiones; shuffle; cache; linaje.",
            "",
            "Pregunta 6 Procesar Streaming: micro-lotes, ventanas, mismos operators que batch,",
            "escribir a sink, checkpoint y offsets; Driver coordina Executors ejecutan.",
        ],
    ),
    (
        "1. QUE PIDE EL EXAMEN Y QUE HIZO EL GRUPO",
        [
            "El Examen Final exige demostrar un pipeline completo de macrodatos:",
            "Pieza A: cluster Apache Spark sobre HDFS, Hadoop Distributed File System,",
            "con un maestro y al menos dos esclavos o workers.",
            "Pieza B: Hive Metastore para que Spark SQL cree bases de datos logicas reales.",
            "Pieza C: Web Scraping automatico desde la PNDA, Plataforma Nacional de Datos Abiertos,",
            "sin descargar el CSV a mano.",
            "Pieza D: flujo ELT, Extract Load Transform, cargando y transformando dentro de Spark SQL.",
            "Pieza E: cuatro consultas de Machine Learning con Spark MLlib:",
            "Multilayer Perceptron, Support Vector Machine, Random Forest y K-Nearest Neighbors.",
            "Pieza F: comparar la misma carga en el cluster multinodo versus una maquina virtual de un solo nodo,",
            "reportando tiempos, uso de recursos y metricas.",
            "Pieza G: informe, presentacion de maximo doce minutos y demo en vivo del cluster.",
            "",
            "Dataset elegido: Listado de egresos hospitalarios enero 2022 a noviembre 2026 del INEN,",
            "categoria Salud en la PNDA. No fue usado por otros grupos ni en evaluaciones previas del curso.",
            "Publicado el 26 de junio de 2024, ultima modificacion usada el 3 de diciembre de 2026.",
            "Tamano: sesenta y nueve mil ciento noventa filas, diez columnas, ocho millones novecientos",
            "cuarenta y cuatro mil noventa y ocho bytes, aproximadamente 8.94 megabytes.",
            "Licencia: Open Data Commons Attribution License.",
        ],
    ),
    (
        "2. GLOSARIO COMPLETO DE SIGLAS (LEER EN VOZ ALTA EN EL AUDIO)",
        [
            "CC531: codigo del curso Analisis en Macrodatos.",
            "INEN: Instituto Nacional de Enfermedades Neoplasicas, hospital especializado en cancer.",
            "PNDA: Plataforma Nacional de Datos Abiertos del Peru.",
            "CKAN: Comprehensive Knowledge Archive Network, software del catalogo de datos abiertos.",
            "API: Application Programming Interface, interfaz HTTP para consultar el catalogo.",
            "HTTP: HyperText Transfer Protocol, protocolo de descarga web del CSV.",
            "CSV: Comma-Separated Values, valores separados por comas, formato tabular de texto.",
            "URL: Uniform Resource Locator, direccion del recurso CSV.",
            "HDFS: Hadoop Distributed File System, sistema de archivos distribuido de Hadoop.",
            "YARN: Yet Another Resource Negotiator, gestor de recursos y contenedores de Hadoop.",
            "NameNode: demonio maestro de HDFS; guarda METADATOS, no los bytes del archivo.",
            "DataNode: demonio que guarda los bloques de datos en disco.",
            "ResourceManager: demonio maestro de YARN; asigna contenedores.",
            "NodeManager: demonio YARN en cada worker; ejecuta contenedores.",
            "JVM: Java Virtual Machine; cada executor de Spark es una JVM.",
            "VM: Virtual Machine; aqui tres maquinas VirtualBox: master, worker1, worker2.",
            "SSH: Secure Shell; acceso remoto, por ejemplo ssh hadoop arroba 192.168.56.10.",
            "IP: direcciones fijas: master 192.168.56.10, worker1 .11, worker2 .12.",
            "Red: solo-anfitrion 192.168.56.0/24.",
            "Spark: Apache Spark version 3.5.8, motor de computo distribuido, aqui sobre YARN.",
            "RDD: Resilient Distributed Dataset, coleccion particionada inmutable con evaluacion perezosa.",
            "DataFrame: tabla distribuida con esquema en Spark SQL.",
            "SQL: Structured Query Language.",
            "Hive: Apache Hive; Spark usa sus clases de Metastore con enableHiveSupport.",
            "Metastore: catalogo de nombres de bases, tablas, columnas y rutas LOCATION.",
            "Derby: Apache Derby, base embebida liviana que guarda solo metadatos locales.",
            "JDBC: Java Database Connectivity; URL jdbc:derby con databaseName metastore_db.",
            "Parquet: formato binario columnar comprimido; ideal en HDFS.",
            "Warehouse: directorio HDFS spark.sql.warehouse.dir donde viven tablas gestionadas.",
            "ELT: Extract Load Transform; primero se carga el crudo y luego se transforma en el motor.",
            "ETL: Extract Transform Load; transforma antes de cargar; NO es el flujo de este proyecto.",
            "ML: Machine Learning. MLlib: Machine Learning library de Spark.",
            "MLP: Multilayer Perceptron, red neuronal feed-forward multicapa.",
            "SVM: Support Vector Machine. LinearSVC: SVM lineal binaria en MLlib.",
            "OneVsRest u OvR: One versus Rest; un clasificador binario por cada clase.",
            "RF: Random Forest, ensamble de arboles de decision.",
            "KNN: K-Nearest Neighbors, clasificacion por voto de los k vecinos mas cercanos.",
            "F1: media armonica de Precision y Recall.",
            "RMSE: Root Mean Square Error. MSE: Mean Squared Error. MAE: Mean Absolute Error.",
            "R cuadrado: coeficiente de determinacion, metricas de regresion teoricas del curso.",
            "LBFGS: Limited-memory Broyden Fletcher Goldfarb Shanno, optimizador del MLP.",
            "OOM: Out Of Memory. tmpfs: sistema de archivos temporal en RAM, tipicamente /tmp.",
            "UUID: Universally Unique Identifier. UBIGEO: codigo de ubicacion geografica del Peru.",
            "LTS: Long Term Support, Ubuntu 26.04.1 LTS. RAM: 1.6 gigabytes por maquina virtual.",
            "CPU: Central Processing Unit. Speedup S igual a tiempo del nodo dividido entre tiempo del cluster.",
            "Si S es menor que uno, el cluster fue MAS LENTO que el nodo unico.",
        ],
    ),
    (
        "3. ARQUITECTURA DEL CLUSTER",
        [
            "Stack: Ubuntu 26.04.1 LTS, VirtualBox, Hadoop 3.3.6, Java 11, Spark 3.5.8, usuario hadoop.",
            "Master en 192.168.56.10: NameNode puerto 9000, ResourceManager YARN, cliente spark-shell,",
            "y Hive Metastore Derby embebido.",
            "Worker1 en 192.168.56.11: DataNode puerto 9866, NodeManager, executor Spark.",
            "Worker2 en 192.168.56.12: DataNode, NodeManager, executor Spark; tambien se usa como",
            "nodo unico con --master local[2].",
            "Replica HDFS factor 2 entre workers.",
            "Configuracion clave: spark.master igual a yarn, deployMode client,",
            "eventLog en hdfs://master:9000/spark-logs,",
            "warehouse en hdfs://master:9000/user/hive/warehouse,",
            "executor memory 512 megabytes, executor instances 1.",
            "",
            "Problema real resuelto: YARN usaba yarn.nodemanager.local-dirs en /tmp que es tmpfs",
            "de solo unos 822 megabytes en RAM. Al llenarse aparecia Disk quota exceeded.",
            "Solucion: redirigir el cache a disco real /home/hadoop/hadoop_data/yarn-nm-local.",
            "Ademas se subio spark.yarn.archive una sola vez para no reenviar unos 300 megabytes",
            "de jars en cada job.",
            "",
            "Nodo unico: en worker2 se detienen DataNode y NodeManager para liberar RAM;",
            "Spark corre local[2]; Metastore y warehouse_nodo1 separados para no chocar con el cluster.",
            "HDFS sigue siendo el mismo cluster; solo cambia el computo.",
            "Comandos de salud: jps; hdfs dfsadmin -report debe mostrar Live datanodes 2;",
            "yarn node -list debe mostrar 2 nodos RUNNING.",
            "Frase clave: Spark no reemplaza a HDFS; lee y escribe en HDFS. YARN reparte CPU y RAM.",
        ],
    ),
    (
        "4. HIVE METASTORE",
        [
            "El Hive Metastore es el catalogo: guarda nombres de bases, tablas, columnas y la ruta",
            "fisica LOCATION de los archivos. Los DATOS viven en HDFS en formato Parquet.",
            "Los METADATOS viven en Derby embebido en el nodo del driver.",
            "Spark 3.5.8 ya incluye clases Hive 2.3.9; no hace falta instalar Apache Hive completo.",
            "Se eligio Derby por ser suficiente para dos personas en secuencia y por la RAM limitada.",
            "Configuracion conceptual: javax.jdo.option.ConnectionURL igual a",
            "jdbc:derby:;databaseName=/home/hadoop/metastore_db;create=true",
            "Verificacion real: CREATE DATABASE IF NOT EXISTS saludfinal;",
            "SHOW DATABASES muestra default y saludfinal.",
            "Frase anti-confusion: Derby NO guarda las 69190 filas; guarda el mapa.",
            "Las filas estan en Parquet bajo el warehouse en HDFS.",
        ],
    ),
    (
        "5. DATASET INEN EN DETALLE",
        [
            "Cada fila es un episodio de egreso hospitalario, es decir un alta, no necesariamente",
            "un paciente distinto. Columnas crudas: numero, UUID, HISTORIA, SEXO, EDAD,",
            "FECHA_INGRESO, FECHA_EGRESO, UBIGEO_LUGAR_RESIDENCIA, LUGAR_RESIDENCIA, FECHA_CORTE.",
            "Columnas derivadas en el ELT: estancia_dias, dias entre ingreso y egreso, rango de 0 a 731,",
            "promedio 7.88 dias; y departamento, primer token de LUGAR_RESIDENCIA en formato",
            "DEPARTAMENTO-PROVINCIA-DISTRITO. Lima concentra unas 39055 residencias.",
            "",
            "Ejemplo concreto memorizable: SEXO FEMENINO, EDAD 95,",
            "FECHA_INGRESO 20230105, FECHA_EGRESO 20230112 implica estancia_dias igual a 7.",
            "LUGAR_RESIDENCIA LIMA-HUAURA-HUACHO implica departamento LIMA.",
            "",
            "Calidad de datos: 222 filas tienen ingreso anterior a enero 2022; no es error porque el",
            "filtro publico es por fecha de egreso; se documentaron y NO se eliminaron.",
            "14889 filas comparten HISTORIA, es decir reingresos del mismo paciente.",
            "Algunas filas tenian comas mal escapadas en LUGAR_RESIDENCIA dejando nulos;",
            "en Machine Learning se filtro con WHERE campos IS NOT NULL.",
        ],
    ),
    (
        "6. WEB SCRAPING AUTOMATIZADO",
        [
            "El enunciado exige identificar, extraer y cargar el dataset directamente desde la PNDA",
            "sin bajar el CSV a mano. El programa Scala Spark hace cuatro pasos.",
            "Paso 1: consulta la API publica CKAN package_show para obtener la URL del CSV mas reciente.",
            "Paso 2: si la API falla por firewall u otro motivo, usa automaticamente una URL de respaldo",
            "conocida del recurso; ambas rutas estan en el codigo y documentadas.",
            "Paso 3: descarga por HTTP con HttpURLConnection desde el driver y escribe en",
            "hdfs:///raw/salud/egresos_hospitalarios.csv",
            "Paso 4: lee el CSV a un DataFrame y escribe Parquet en",
            "hdfs:///raw/salud/egresos_hospitalarios.parquet",
            "Evidencia real de ejecucion: mensaje de fallback de CKAN, luego",
            "Descargados 8944098 bytes, Filas leidas 69190, WEB_SCRAPING_OK.",
            "Esos bytes y filas coinciden con el archivo oficial del INEN.",
            "Frase de defensa: el fallback no es trampa; es resiliencia documentada.",
        ],
    ),
    (
        "7. PROCESO ELT VERSUS ETL",
        [
            "ETL significa Extract Transform Load: se transforma antes de cargar al almacen.",
            "ELT significa Extract Load Transform: primero se carga el crudo y luego se transforma",
            "dentro del motor, aqui Spark SQL sobre la base logica saludfinal.",
            "Extract ya ocurrio en el scraping.",
            "Load: CREATE TABLE egresos_raw USING PARQUET LOCATION del Parquet en HDFS;",
            "no se mueven bytes, solo se registra el esquema en el Metastore.",
            "Transform: CREATE TABLE egresos_clean AS SELECT con limpieza de fechas nulas,",
            "calculo de estancia_dias y departamento. Resultado: 69190 filas en clean,",
            "igual que en raw en la corrida documentada.",
            "Frase de dominio: Extract es scraping, Load es egresos_raw, Transform es egresos_clean",
            "con las features que alimentan el Machine Learning.",
        ],
    ),
    (
        "8. MACHINE LEARNING — CUATRO CONSULTAS CON NUMEROS EXACTOS",
        [
            "Limitaciones de Spark MLlib y decisiones del grupo:",
            "No existe MultilayerPerceptronRegressor ni SVM de regresion nativos;",
            "por eso estancia_dias, que es decimal, se discretizo en tres cuantiles bajo, medio y alto,",
            "y se resolvio como clasificacion multiclase. El enunciado permite derivar o crear.",
            "No existe clasificador KNN en MLlib; se implemento con crossJoin, distancia euclidea,",
            "Window y votacion de k igual a 5 vecinos.",
            "Por RAM de 1.6 gigabytes por VM se uso una muestra del 30 por ciento: 20829 filas,",
            "con los mismos hiperparametros y semilla en cluster y en nodo unico.",
            "",
            "Consulta 3.1 Multilayer Perceptron, rango de estancia.",
            "Pregunta: se puede predecir si la estancia sera corta, media o larga con edad, sexo",
            "y departamento. Features: vector de 7, capas 7,4,3, veinte iteraciones.",
            "Accuracy 0.3948, F1 0.3202, Precision 0.2860, Recall 0.3948.",
            "Interpretacion: apenas sobre el azar de aproximadamente 33 por ciento en tres clases.",
            "La estancia depende sobre todo de la condicion clinica, que NO esta en el dataset.",
            "Perdida LBFGS de entrenamiento: aproximadamente 1.111 baja a 1.061.",
            "",
            "Consulta 3.2 SVM con OneVsRest, misma etiqueta.",
            "LinearSVC envuelto en OneVsRest, tres clasificadores binarios.",
            "Accuracy 0.3872, F1 0.3353, Precision 0.3744, Recall 0.3872.",
            "Conclusion: muy similar al MLP; el limite es la senal en los datos, no el algoritmo.",
            "",
            "Consulta 3.3 Random Forest, sexo del paciente.",
            "Features: edad, estancia_dias, departamento one-hot. Quince arboles, profundidad maxima 5.",
            "Accuracy 0.6267, F1 0.5470, Precision 0.6190, Recall 0.6267.",
            "LINEA BASE CRITICA: aproximadamente 61 por ciento de la clase mayoritaria FEMENINO.",
            "Random Forest esta unos 2 puntos por encima: ganancia MODESTA. Decirlo asi da credibilidad.",
            "",
            "Consulta 3.4 KNN propio, sexo.",
            "k igual a 5, muestra practica 60 filas de prueba contra 4166 de entrenamiento",
            "para que el crossJoin sea viable en estas VMs.",
            "Accuracy 0.6000, F1 0.5835, Precision 0.6026, Recall 0.6000.",
            "Cerca de Random Forest, con F1 un poco mas balanceado. n_test=60: NO comparar 1 a 1 con RF.",
            "",
            "Consulta 3.5 RandomForestRegressor CONTINUO sobre estancia_dias (Luis_2).",
            "Cubre las metricas de regresion que pide el enunciado: RMSE, MSE, MAE y R cuadrado.",
            "Resultado: RMSE 14.24, MSE 202.77, MAE 7.74, R cuadrado 0.149.",
            "Media real en test aproximadamente 8.12 dias; desviacion estandar aproximadamente 15.44.",
            "Predecir siempre el promedio daria RMSE igual a esa desviacion; el modelo baja a 14.24:",
            "mejora real pero chica. R cuadrado 0.149 significa que edad, sexo y departamento explican",
            "apenas unos 15 por ciento de la variacion de la estancia.",
            "IMPORTANTE: estas metricas 3.5 se calcularon offline con Python scikit-learn reproduciendo",
            "el mismo preprocesamiento; el archivo ml/ML_Regresion_Continua_Estancia.scala esta listo",
            "para ejecutarse en Spark cuando las VMs esten disponibles.",
            "",
            "Matrices de confusion clave: MLP recall de la clase alta de estancia es 0.0 exacto",
            "(cero predicciones de clase 2 en 4083 filas de prueba). Random Forest sexo: recall",
            "FEMENINO aproximadamente 94 por ciento, recall MASCULINO aproximadamente 13.9 por ciento.",
            "",
            "Las metricas de clasificacion son IDENTICAS entre cluster y nodo unico porque entrenan",
            "la misma muestra con la misma semilla. Lo que cambia es el tiempo de ejecucion.",
        ],
    ),
    (
        "9. METRICAS — DEFINICIONES PARA ESTUDIAR",
        [
            "Accuracy igual a aciertos entre total.",
            "Precision igual a verdaderos positivos entre verdaderos positivos mas falsos positivos:",
            "de lo que predije positivo, cuanto era correcto.",
            "Recall igual a verdaderos positivos entre verdaderos positivos mas falsos negativos:",
            "de todos los positivos reales, cuantos encontre.",
            "F1 igual a dos veces Precision por Recall dividido entre Precision mas Recall.",
            "MSE Mean Squared Error: media de errores al cuadrado.",
            "RMSE Root Mean Square Error: raiz de MSE, misma unidad que la variable.",
            "MAE Mean Absolute Error: media del valor absoluto del error.",
            "R cuadrado: uno menos suma de cuadrados residuales entre suma total; uno es perfecto.",
            "Aunque el curso pide conocer metricas de regresion, en este proyecto la estancia se",
            "abordo como clasificacion por las limitaciones de MLlib ya explicadas.",
        ],
    ),
    (
        "10. COMPARACION CLUSTER VERSUS NODO UNICO",
        [
            "Tiempos reales medidos en segundos, desde el inicio de spark-shell hasta el ultimo log:",
            "Web Scraping: cluster 259, nodo unico 186. Gana el nodo unico.",
            "ELT: cluster 387, nodo unico 186. Gana el nodo unico.",
            "Machine Learning MLP mas SVM: cluster 726, nodo unico 352. Gana el nodo unico.",
            "Machine Learning Random Forest mas KNN: cluster 633, nodo unico 306. Gana el nodo unico.",
            "Speedup S igual a tiempo nodo entre tiempo cluster: valores reales entre 0.48 y 0.72,",
            "siempre menor que uno en las cuatro tareas.",
            "",
            "Explicacion de veinte segundos: el dataset de unos 9 megabytes y las muestras de ML",
            "de hasta veintiun mil filas son pequenos frente al costo fijo de orquestar YARN real:",
            "negociar contenedores con el ResourceManager, arrancar executors en JVMs separadas,",
            "y comunicar por red master y workers, todo sobre un unico PC fisico compartiendo recursos",
            "entre tres VMs de apenas 1.6 gigabytes de RAM. En un cluster real con mas nodos, mas RAM",
            "y datasets de cientos de gigabytes, el balance se invierte y el paralelismo gana.",
            "Frase de dominio: que el nodo sea mas rapido no es un fracaso; es la leccion correcta",
            "de sistemas distribuidos a pequena escala.",
        ],
    ),
    (
        "11. TEORIA PUENTE MAPREDUCE HDFS SPARK",
        [
            "MapReduce: el programador escribe Map y Reduce; el framework reparte, agrupa y tolera fallos.",
            "Map convierte un par clave valor en lista de pares intermedios.",
            "Shuffle y Sort agrupan por clave y mueven datos por la red.",
            "Reduce combina todos los valores de una clave.",
            "Combiner es un mini-reduce local opcional para reducir trafico de red.",
            "En Spark, map flatMap filter se parecen a Map; reduceByKey se parece a Reduce con combine.",
            "Preferir reduceByKey a groupByKey porque combina localmente y mueve menos datos.",
            "",
            "HDFS: un archivo es una secuencia de bloques replicados. NameNode guarda metadatos.",
            "DataNode guarda bloques. El cliente pregunta metadatos al NameNode y lee o escribe",
            "directo con los DataNodes.",
            "",
            "Spark: las transformaciones son lazy, perezosas; no ejecutan hasta una accion como",
            "show, count, write o fit. El plan es un DAG, grafo dirigido aciclico, de stages",
            "separados por shuffles. Driver orquesta; executors ejecutan tasks sobre particiones.",
        ],
    ),
    (
        "12. GUION ORAL DE DOCE MINUTOS Y PREGUNTAS DIFICILES",
        [
            "Minuto 0 a 1: mostrar jps, hdfs dfsadmin -report y yarn node -list.",
            "Decir: este es el cluster de tres nodos, NameNode y ResourceManager en master,",
            "DataNode y NodeManager en los dos workers.",
            "Minuto 1 a 4: lanzar Web Scraping en vivo con spark-shell --master yarn -i WebScrapingPNDA.scala.",
            "Mientras corre explicar dataset INEN, 69190 filas, CKAN y fallback.",
            "Minuto 4 a 6: SHOW DATABASES y SELECT de saludfinal.egresos_clean LIMIT 10;",
            "mostrar Metastore y ELT raw a clean.",
            "Minuto 6 a 9: tabla de las cuatro metricas ML con interpretacion honesta,",
            "estancia cerca de 0.39, sexo Random Forest 0.63 contra baseline 0.61, KNN propio.",
            "Minuto 9 a 11: tabla de tiempos y speedup menor que uno.",
            "Minuto 11 a 12: cierre: pipeline completo reproducible, metricas iguales, tiempos distintos.",
            "Si piden ML en vivo: Random Forest en local[2] en worker2, unos cinco minutos.",
            "",
            "Pregunta: por que no regresion de estancia si es decimal.",
            "Respuesta: MLlib no trae MLP ni SVM regressor; se discretizo en tres cuantiles.",
            "Pregunta: accuracy 0.39 no es malo.",
            "Respuesta: es casi azar; lo reportamos asi; demografia no basta para estancia clinica.",
            "Pregunta: Random Forest 62 por ciento es bueno.",
            "Respuesta: solo unos dos puntos sobre la mayoria 61 por ciento; lift pequeno.",
            "Pregunta: por que KNN solo 60 filas de test.",
            "Respuesta: crossJoin es orden n por m; VMs de 1.6 GB obligan a acotar.",
            "Pregunta: fallo el scraping si usaron URL de respaldo.",
            "Respuesta: no; flujo automatico con resiliencia; bytes coinciden con el oficial.",
            "Pregunta: donde esta Hive de verdad.",
            "Respuesta: Metastore Derby embebido mas warehouse HDFS; sin HiveServer2 por RAM.",
            "Pregunta: por que metricas iguales en cluster y nodo.",
            "Respuesta: misma muestra, mismos hiperparametros, misma semilla; cambia el runtime.",
        ],
    ),
    (
        "13. CONCLUSIONES Y MENSAJE UNICO PARA MEMORIZAR",
        [
            "Conclusion 1: se reconstruyo el cluster Hadoop del parcial y se agrego Spark 3.5.8",
            "sobre YARN con Hive Metastore operativo, verificado con corridas reales.",
            "Conclusion 2: el Web Scraping extrajo automaticamente las 69190 filas del INEN",
            "sin descarga manual, con mecanismo de respaldo.",
            "Conclusion 3: el ELT genero egresos_clean con columnas derivadas verificadas.",
            "Conclusion 4: las consultas ML son reproducibles; estancia cerca de 0.39 con recall 0",
            "en clase alta del MLP; sexo RF 0.6267 vs baseline 0.6081; KNN 0.6000 con n=60.",
            "Conclusion 5: regresion continua 3.5 con R cuadrado 0.149 y RMSE 14.24 confirma poca senal.",
            "Conclusion 6: nodo unico mas rapido; speedup entre 0.48 y 0.72 por costo fijo de YARN.",
            "",
            "MENSAJE UNICO: pipeline real Salud, PNDA, HDFS, Hive, Spark SQL, MLlib.",
            "Estancia casi no se predice; sexo apenas supera la mayoria; R cuadrado bajo en regresion;",
            "nodo mas rapido a esta escala. Eso es dominio del tema, no debilidad.",
            "",
            "Cierre: accuracies 0.3948, 0.3872, 0.6267, 0.6000; baseline 60.81; RMSE 14.24; R2 0.149;",
            "speedup menor que 1; ejemplo 7 dias LIMA.",
        ],
    ),
    (
        "14. CHECKLIST PRE-EXPOSICION Y AUTOEVALUACION",
        [
            "Checklist: tres VMs encendidas; SSH responde; Live datanodes 2; dos nodos YARN RUNNING;",
            "tabla saludfinal.egresos_clean con 69190 filas; script de scraping listo;",
            "diapositivas con tabla ML y tabla de tiempos; frases de linea base y speedup ensayadas;",
            "informe PDF a mano.",
            "",
            "Autoevaluacion sin mirar:",
            "Uno: expandir HDFS, YARN, ELT, MLP, SVM, KNN, PNDA, CKAN, INEN.",
            "Dos: dibujar master versus workers con demonios.",
            "Tres: diferencia Metastore versus warehouse.",
            "Cuatro: ejemplo paciente 95 anos, estancia 7, departamento LIMA.",
            "Cinco: las cuatro accuracies y la baseline de sexo.",
            "Seis: explicar por que speedup menor que uno en veinte segundos.",
            "Siete: que problema resolvio yarn.nodemanager.local-dirs.",
            "",
            "Archivos del proyecto de referencia: scala/WebScrapingPNDA.scala,",
            "sparksql/ELT_CargaYTransformacion.scala, ml/ML_Regresion_MLP_SVM.scala,",
            "ml/ML_Clasificacion_RF_KNN.scala, resultados JSON, informe, presentacion,",
            "Guion_Demo_EnVivo.md.",
        ],
    ),
]


class PackPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, "Fuente NotebookLM — Examen Final INEN / CC531 — NO inventar datos fuera de este PDF", align="L")
        self.ln(7)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-11)
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 8, f"pag. {self.page_no()}", align="C")


def main():
    pdf = PackPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(12, 14, 12)
    pdf.set_auto_page_break(auto=True, margin=14)

    font = Path(r"C:\Windows\Fonts\arial.ttf")
    bold = Path(r"C:\Windows\Fonts\arialbd.ttf")
    italic = Path(r"C:\Windows\Fonts\ariali.ttf")
    pdf.add_font("ArialUni", "", str(font))
    pdf.add_font("ArialUni", "B", str(bold if bold.exists() else font))
    pdf.add_font("ArialUni", "I", str(italic if italic.exists() else font))

    # Cover
    pdf.add_page()
    pdf.set_fill_color(*ACCENT)
    pdf.rect(0, 0, 210, 55, style="F")
    pdf.set_xy(12, 12)
    pdf.set_font("ArialUni", "B", 16)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(186, 7, "FUENTE COMPLETA PARA NotebookLM", align="C")
    pdf.set_x(12)
    pdf.set_font("ArialUni", "", 11)
    pdf.multi_cell(
        186,
        6,
        "Examen Final CC531 — Egresos hospitalarios INEN\n"
        "Sube este PDF como fuente → genera Audio Overview + Video de estudio",
        align="C",
    )
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(12, 62)
    pdf.set_font("ArialUni", "", 10)
    pdf.multi_cell(
        186,
        5,
        "Este archivo esta escrito de forma DENSA y LITERAL para que un sistema de audio/video "
        "pueda narrar el proyecto sin inventar. Contiene: mapa del examen, glosario de TODAS las "
        "siglas, arquitectura, Metastore, dataset, scraping, ELT, 4 consultas ML con numeros "
        "exactos, metricas, comparacion cluster vs nodo, teoria puente, guion 12 min, preguntas "
        "dificiles, conclusiones y autoevaluacion.\n\n"
        "Idioma de salida esperado: espanol. Proposito: estudiar para la exposicion oral.",
    )
    pdf.ln(2)
    pdf.set_font("ArialUni", "B", 11)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(186, 6, "Indice de bloques")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("ArialUni", "", 9)
    for i, (title, _) in enumerate(BLOCKS):
        pdf.multi_cell(186, 4.5, f"{i}. {title}")

    for title, lines in BLOCKS:
        pdf.add_page()
        pdf.set_fill_color(*ACCENT)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("ArialUni", "B", 11)
        pdf.cell(pdf.epw, 8, f"  {title[:90]}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(2)
        for line in lines:
            if not line:
                pdf.ln(1.5)
                continue
            # emphasize key labels
            if line.startswith("REGLAS") or line.startswith("LINEA BASE") or line.startswith("MENSAJE") or line.startswith("Conclusion") or line.startswith("Pieza ") or line.startswith("Paso ") or line.startswith("Consulta ") or line.startswith("Pregunta:") or line.startswith("Respuesta:") or line.startswith("Frase ") or line.startswith("DOMINIO") or line.startswith("Ejemplo") or line.startswith("Minuto"):
                pdf.set_font("ArialUni", "B", 9)
                pdf.set_text_color(*ACCENT if line.startswith(("REGLAS", "LINEA", "MENSAJE")) else (0, 0, 0))
            else:
                pdf.set_font("ArialUni", "", 9)
                pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(pdf.epw, 4.3, line)
            pdf.set_text_color(0, 0, 0)

    # Final recap page — ultra dense for audio closing
    pdf.add_page()
    pdf.set_font("ArialUni", "B", 12)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(pdf.epw, 6, "HOJA FLASH — 60 SEGUNDOS FINALES DEL AUDIO")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("ArialUni", "", 9)
    flash = [
        "Uno: cluster Spark 3.5.8 sobre YARN y HDFS, master mas dos workers, base saludfinal.",
        "Dos: scraping PNDA CKAN con fallback, 8944098 bytes, 69190 filas a Parquet en HDFS.",
        "Tres: ELT egresos_raw a egresos_clean con estancia_dias y departamento.",
        "Cuatro: MLP 0.3948, SVM 0.3872, Random Forest 0.6267, KNN 0.6000; baseline sexo 61 por ciento.",
        "Cinco: nodo unico mas rapido; speedup menor que uno por overhead YARN en VMs de 1.6 GB.",
        "Ejemplo: mujer 95 anos, 7 dias de estancia, departamento LIMA.",
        "Recuerda expandir cada sigla la primera vez. No inventes numeros. Estudia para la oral.",
    ]
    for line in flash:
        pdf.multi_cell(pdf.epw, 5, line)
        pdf.ln(1)

    pdf.output(str(OUT))
    print(f"OK {OUT}")
    print(f"pages={pdf.page_no()} bytes={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
