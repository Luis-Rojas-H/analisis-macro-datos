# Guion para la demo en vivo — Examen Final CC531

Todos los comandos están listos para copiar y pegar. Usuario/clave de las 3 VMs: `hadoop` / `hadoop`.
IPs: master=192.168.56.10, worker1=192.168.56.11, worker2=192.168.56.12.

---

## ANTES de entrar a clase (hacerlo con tiempo, no en vivo)

### 1. Encender las 3 VMs

```
"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" startvm master --type headless
"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" startvm worker1 --type headless
"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" startvm worker2 --type headless
```

Esperar ~1-2 minutos a que arranquen (a veces una VM se queda pegada arrancando; si después de 2 min
`ssh hadoop@192.168.56.1X` no responde, hacer `poweroff` y `startvm` de nuevo a esa VM puntual).

### 2. Verificar que el clúster esté sano

Conectarse a master:
```
ssh hadoop@192.168.56.10
```

Dentro de master, cargar el entorno (hacerlo en cada sesión SSH nueva):
```
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/home/hadoop/hadoop
export HADOOP_CONF_DIR=/home/hadoop/hadoop/etc/hadoop
export YARN_CONF_DIR=/home/hadoop/hadoop/etc/hadoop
export SPARK_HOME=/home/hadoop/spark
export PATH=$PATH:$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$SPARK_HOME/bin:$SPARK_HOME/sbin
```

Verificar demonios y clúster:
```
jps
hdfs dfsadmin -report | grep -E "Live datanodes|^Name:"
yarn node -list
```

Debe decir **"Live datanodes (2)"** y **2 nodos RUNNING** en YARN. Si falta alguno, en ese worker:
```
ssh hadoop@192.168.56.1X
export HADOOP_HOME=$HOME/hadoop; export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export PATH=$PATH:$HADOOP_HOME/sbin:$HADOOP_HOME/bin
hdfs --daemon start datanode
yarn --daemon start nodemanager
```

Si falta el NameNode/ResourceManager en master:
```
hdfs --daemon start namenode
yarn --daemon start resourcemanager
```

### 3. Confirmar que los datos ya están cargados (para no depender de que el scraping corra bien justo ese día)

```
spark-shell --master yarn
```
Dentro del shell:
```scala
spark.sql("SHOW DATABASES").show()
spark.sql("SELECT COUNT(*) FROM saludfinal.egresos_clean").show()
```
Debe mostrar `saludfinal` y **69190**. Si por algo la tabla no existe, hay que volver a correr el ELT
(`scala/WebScrapingPNDA.scala` y luego `sparksql/ELT_CargaYTransformacion.scala`, los dos con
`spark-shell --master yarn -i <archivo>.scala`) **antes** de la clase, no en vivo (tardan ~5-10 min).

---

## DURANTE la exposición (12 minutos, con el profesor mirando)

**Idea clave:** el clúster real tarda minutos en cada paso (está limitado a VMs de 1.6 GB de RAM). No
alcanza para correr todo el pipeline de cero en 12 minutos. La estrategia es: lanzar UNA cosa real en
vivo (para que quede claro que no es inventado) y mostrar el resto ya ejecutado con sus logs/resultados
reales como evidencia, mientras se explica.

### Minuto 0-1 — Mostrar que el clúster es real

```
jps
hdfs dfsadmin -report | grep -E "Live datanodes|^Name:"
yarn node -list
```
(Decir: "este es el clúster de 3 nodos, NameNode y ResourceManager en master, DataNode y NodeManager en
los 2 workers, ya funcionando".)

### Minuto 1-4 — Correr el Web Scraping EN VIVO

Esto es lo más convincente: se ve la descarga real ocurriendo.
```
spark-shell --master yarn -i scala/WebScrapingPNDA.scala
```
Mientras corre (tarda ~4-5 min en el clúster), seguir explicando con las diapositivas de arquitectura,
dataset y Hive Metastore. Al terminar debe imprimir:
```
Descargados 8944098 bytes a hdfs:///raw/salud/egresos_hospitalarios.csv
Filas leidas del CSV extraido: 69190
WEB_SCRAPING_OK
```

### Minuto 4-6 — Probar que la base de datos lógica funciona (instantáneo)

En el mismo `spark-shell` que sigue abierto:
```scala
spark.sql("SHOW DATABASES").show()
spark.sql("SELECT * FROM saludfinal.egresos_clean LIMIT 10").show()
spark.sql("SELECT departamento, COUNT(*) AS n FROM saludfinal.egresos_clean GROUP BY departamento ORDER BY n DESC LIMIT 5").show()
```
(Esto usa la tabla que ya se cargó antes de clase — no hay que esperar el ELT completo en vivo.)

### Minuto 6-9 — Mostrar ML (resultados reales + lectura honesta)

Explicar que cada consulta tarda 5–12 min en estas VMs; mostrar JSON/logs e informe. Números:

| Consulta | Métrica clave | Lectura oral (una frase) |
|---|---|---|
| 3.1 MLP estancia | Acc 0.3948 · F1 0.3202 | ≈ azar 33 %; **recall clase alta = 0** (nunca la predice) |
| 3.2 SVM estancia | Acc 0.3872 · F1 0.3353 | Similar; sí emite a veces la clase alta |
| 3.3 Random Forest sexo | Acc 0.6267 · F1 0.5470 | Baseline mayoría **60.8 %** → lift ≈1.9 pts; recall MASCULINO ≈14 % |
| 3.4 KNN propio sexo | Acc 0.6000 · F1 0.5835 | n_test=60 (no comparar 1:1 con RF) |
| 3.5 RF Regressor estancia | RMSE 14.24 · MAE 7.74 · R² 0.149 | vs std≈15.44 (predecir la media); mejora chica |

**Si el profesor pide ver una corriendo en vivo:** Random Forest clasificación (estable). En worker2:
```
ssh hadoop@192.168.56.12
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/home/hadoop/hadoop
export HADOOP_CONF_DIR=/home/hadoop/hadoop/etc/hadoop
export SPARK_HOME=/home/hadoop/spark
export PATH=$PATH:$HADOOP_HOME/bin:$SPARK_HOME/bin
spark-shell --master local[2] --conf spark.driver.memory=512m --conf spark.sql.warehouse.dir=hdfs://master:9000/user/hive/warehouse_nodo1 -i ml/ML_Clasificacion_RF_KNN.scala
```
Tarda ~5 min en nodo único.

**Si piden la regresión continua 3.5 en vivo** (idealmente corrida ANTES de clase en el clúster):
```
spark-shell --master yarn -i ml/ML_Regresion_Continua_Estancia.scala
```
Si las VMs no alcanzaron: mostrar `resultados/ml_regresion_estancia.json` y decir con claridad que las
métricas RMSE/MSE/MAE/R² se reprodujeron offline con el mismo preprocesamiento (documentado en el
informe); el `.scala` está listo para Spark.

### Minuto 9-11 — Comparación clúster vs. nodo único + speedup

Tabla de tiempos con columna **speedup = T_nodo / T_clúster** (valores entre ≈0.48× y 0.72×): el nodo
único fue más rápido en las 4 tareas porque el dataset (~9 MB) es chico frente al costo fijo de YARN
en VMs de 1.6 GB. Eso es el resultado *correcto* a esta escala.

### Minuto 11-12 — Cierre y preguntas

---

## Plan B — si algo falla en vivo

- **Si una VM no responde por SSH:** suele ser que se quedó pegada arrancando (visto varias veces en
  esta sesión). Apagarla y volver a prenderla: `VBoxManage poweroff <vm>` seguido de
  `VBoxManage startvm <vm> --type headless`, esperar 1 minuto.
- **Si aparece "Disk quota exceeded" o el proceso muere solo:** es falta de RAM. Antes de la demo,
  bajar la carga: detener el SecondaryNameNode en master si está corriendo
  (`hdfs --daemon stop secondarynamenode`) para liberar memoria.
- **Si el scraping en vivo falla por la API externa:** el propio código ya tiene un *fallback*
  automático a la URL directa del CSV — no hace falta intervenir, solo esperar a que el mensaje de
  "no se pudo consultar la API" aparezca y siga solo.
- **Si todo falla y no hay tiempo:** mostrar directamente el informe con las capturas reales
  (`informe/Informe_Final.pdf`) y los JSON de resultados — son evidencia real de ejecuciones ya hechas,
  con fecha y hora.
