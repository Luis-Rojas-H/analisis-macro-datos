# Reporte de cumplimiento — Examen Final CC531

## Resumen ejecutivo

Esta pasada se enfocó en subsanar huecos de interpretación y de entregables que el enunciado pide
explícitamente y que no estaban cerrados: (1) una consulta de regresión continua con RMSE/MSE/MAE/R²
(el enunciado la pide aparte de las 4 consultas de clasificación-por-discretización ya hechas), (2)
columna de speedup en la tabla de tiempos, (3) línea base de mayoría para las consultas de sexo (Random
Forest/KNN) con una lectura honesta de cuánto aporta realmente el modelo, (4) matrices de confusión y
recall por clase para MLP/SVM/RF/KNN, calculadas desde los JSON reales ya producidos en el clúster, y
(5) JSON de las consultas SQL del ELT como entregable aparte. Nada de lo que ya funcionaba (scraping,
ELT, pipeline de los 4 modelos, arquitectura, demo) se tocó más allá de 1-2 frases de aclaración.

**Qué ya estaba bien:** el clúster, Hive Metastore, el scraping automatizado, el ELT, y las 4 consultas
de ML (3.1-3.4) con datos 100% reales de ejecuciones en el clúster y en el nodo único, documentados con
capturas reales y verificados cruzando al menos un cálculo independiente.

**Riesgo residual:** la consulta de regresión continua (3.5) no se corrió en Spark/el clúster en esta
pasada porque las VMs estaban apagadas; sus métricas se calcularon localmente en Python/scikit-learn
reproduciendo exactamente el mismo preprocesamiento, y el `.scala` equivalente queda listo pero sin
ejecutar. Si el profesor pide ver el `.scala` de 3.5 corriendo en vivo, hay que levantar las VMs primero
(ver `Guion_Demo_EnVivo.md`) — no está cubierto por el guion de demo actual, que fue escrito antes de
esta consulta.

## Tabla de cumplimiento del enunciado

| # | Requisito del enunciado | Estado | Evidencia (ruta archivo) | Notas |
|---|---|---|---|---|
| 1 | Clúster Spark + HDFS (≥1 maestro + 2 esclavos) | Cumple | `informe/Informe_Final.tex` secc. "Implementación del clúster"; `informe/capturas/img_hdfs_report.png`, `img_yarn_nodes.png` | Reutiliza las 3 VMs del Parcial; Spark 3.5.8 sobre Hadoop 3.3.6/YARN, verificado con `jps`/`hdfs dfsadmin -report`/`yarn node -list` reales |
| 2 | Hive Metastore "a modo de investigación" | Cumple | `informe/Informe_Final.tex` secc. "Configuración de Hive Metastore"; `img_hive_metastore.png` | Derby embebido, documentado como investigación propia (no hay manual de clase) |
| 3 | VM de un solo nodo (para comparación) | Cumple | `informe/Informe_Final.tex` secc. "VM de un solo nodo" | Mismo Spark/Hive, `warehouse_nodo1` separado en HDFS |
| 4 | Web Scraping automatizado (sin descarga manual) | Cumple | `scala/WebScrapingPNDA.scala`; `img_scraping.png` | API CKAN + fallback a URL directa real (ocurrió en una corrida real) |
| 5 | Carga a Parquet en HDFS | Cumple | `scala/WebScrapingPNDA.scala` (líneas de `.write.parquet`); `hdfs:///raw/salud/egresos_hospitalarios.parquet` | 8 944 098 bytes, 69 190 filas reales |
| 6 | ELT (Extract→Load→Transform) vía Spark SQL | Cumple | `sparksql/ELT_CargaYTransformacion.scala`, `db/ELT_saludfinal.sql` | `egresos_raw`→`egresos_clean`, deriva `estancia_dias`/`departamento` |
| 7 | Base de datos lógica (Spark SQL/Hive) | Cumple | `db/ELT_saludfinal.sql` (`CREATE DATABASE saludfinal`) | Verificado con `SHOW DATABASES`/`SELECT COUNT(*)` reales |
| 8 | Dataset de Salud, con fuente/fecha/investigaciones previas | Cumple | `informe/Informe_Final.tex` secc. "Fuente y publicación" | INEN, egresos hospitalarios; se agregaron 2 referencias de contexto (MINSA Anuario, INEI Compendio) aclarando que ninguna cita este archivo específico |
| 9 | JSON de las consultas SQL | **Subsanado esta pasada** | `resultados/sql/conteo_raw_clean.json`, `departamento_groupby.json`, `estancia_minmaxavg.json` | Generados por `scripts/offline_compute_all.py`, verificados contra el promedio real impreso por Spark (7.880401792166498, coincide exacto) |
| 10 | Consulta 3.1 MLP sobre campo decimal | Cumple | `ml/ML_Regresion_MLP_SVM.scala`; `resultados/ml_mlp_estancia.json` | Discretizado por limitación de MLlib (documentado); accuracy=0.3948 |
| 11 | Consulta 3.2 SVM sobre campo decimal | Cumple | mismo script; `resultados/ml_svm_estancia.json` | `OneVsRest`+`LinearSVC`; accuracy=0.3872 |
| 12 | Consulta 3.3 Random Forest (clasificación) | Cumple | `ml/ML_Clasificacion_RF_KNN.scala`; `resultados/ml_randomforest_sexo.json` | accuracy=0.6267 |
| 13 | Consulta 3.4 KNN (clasificación, propio) | Cumple | mismo script; `resultados/ml_knn_sexo.json` | Fuerza bruta `crossJoin`+distancia euclídea; accuracy=0.6000, n=60 |
| 14 | Métricas de regresión (RMSE, MSE, MAE, R²) | **Subsanado esta pasada** | `ml/ML_Regresion_Continua_Estancia.scala` (listo, no ejecutado); `resultados/ml_regresion_estancia.json` | Calculado localmente (Python/sklearn) por VMs apagadas; RMSE=14.24, MAE=7.74, R²=0.149 |
| 15 | Matrices de confusión / lectura de errores por clase | **Subsanado esta pasada** | `resultados/analisis_baseline_confusion.json`; `informe/Informe_Final.tex` secc. 6.1-6.4 | MLP nunca predice la clase 2 (recall=0.0); RF predice casi siempre la clase mayoritaria |
| 16 | Línea base / baseline de comparación | **Subsanado esta pasada** | mismo JSON; informe secc. 6.3/6.4 | RF: 60.8 % base vs 62.67 % modelo; KNN: 53.3 % base vs 60.0 % modelo (n=60, no comparable 1 a 1) |
| 17 | Comparación clúster vs. nodo único: tiempos | Cumple | informe secc. 7.1 | 4 tareas medidas, tiempos reales |
| 18 | Speedup explícito | **Subsanado esta pasada** | informe secc. 7.1, cuadro de tiempos | Speedup=T_nodo/T_cluster, 0.48×-0.72× (correcto que sea <1 aquí) |
| 19 | Comparación de CPU/memoria | Cumple | `img_top_recursos.png`; informe secc. 7.2 | Captura real de `top` en los 3 nodos |
| 20 | Comparación de métricas de ML cluster vs. nodo | Cumple | informe secc. 7.3 (cuadro) | Métricas idénticas (misma semilla), esperado y explicado |
| 21 | Gráfico de pérdida de entrenamiento | Cumple | `ml/Extraer_PerdidaMLP.scala`; `img_perdida_mlp.png` | `objectiveHistory` real, 21 iteraciones |
| 22 | Capturas de evidencia real | Cumple | `informe/capturas/*.png` (10 imágenes) | Todas generadas desde texto de salida real capturado |
| 23 | Códigos `.scala` entregados | Cumple | `scala/`, `sparksql/`, `ml/` (6 scripts) | Incluye el nuevo `ML_Regresion_Continua_Estancia.scala` |
| 24 | Script de Spark SQL (creación/carga/transformación) | Cumple | `db/ELT_saludfinal.sql` | — |
| 25 | Demo en vivo en clase | Cumple | `Guion_Demo_EnVivo.md` | Guion de 12 min con comandos reales y Plan B; **no cubre aún 3.5** (ver pendientes) |
| 26 | Informe | Cumple | `informe/Informe_Final.pdf` (12 páginas, recompilado sin errores ni overfull) | Incluye todas las subsanaciones de esta pasada |
| 27 | Presentación | Cumple | `presentacion/Presentacion_Final.pdf` (14 páginas, recompilado sin errores) | Tema `metropolis`, actualizada con baseline/speedup/lectura honesta |
| 28 | Dataset entregado | Cumple | `dataset/Listado_pacientes_egresados_hospitalizacion_ene2022_nov2026.csv` | 69 190 filas reales |

## Mejoras realizadas en esta pasada

- **A) Regresión continua (RMSE/MSE/MAE/R²):** nuevo `ml/ML_Regresion_Continua_Estancia.scala` (listo
  para el clúster, no ejecutado por VMs apagadas) + cálculo real offline en
  `scripts/offline_compute_all.py` → `resultados/ml_regresion_estancia.json` y
  `resultados/ml_regresion_estancia_predicciones.json`. Integrado en informe (secc. 6.5) y presentación
  (conclusiones). **3 revisiones:** (1) Corrección: sí implementa RMSE/MSE/MAE/R² con mismas
  features/filtros/muestra que 3.1-3.4, documentado como offline por falta de clúster — OK. (2)
  Coherencia: el valor de MIN/MAX/AVG(estancia_dias) calculado por el mismo script coincide exacto
  (7.880401792166498) con el que imprimió Spark en la corrida real ya documentada — valida la
  reproducción — OK. (3) Defensa oral: "RMSE=14.24 vs. desviación estándar=15.44 → el modelo mejora poco
  sobre predecir siempre el promedio; R²=0.149" se explica en <30s con números — OK.
- **B) Speedup:** columna añadida a la tabla de tiempos (informe secc. 7.1) y mencionada en la
  presentación. Definición única: `T_nodo_único / T_cluster`. **3 revisiones:** Corrección OK (una sola
  definición, consistente en informe y presentación); Coherencia OK (los 4 valores son <1, consistente
  con "nodo único más rápido" ya afirmado); Defensa oral OK ("speedup<1 es el resultado correcto aquí
  porque el dataset es chico frente al costo fijo de YARN").
- **C) Lectura profesional "predecir sexo":** baseline de mayoría agregado (RF: 60.81 %, KNN: 53.33 %)
  y la frase "funciona razonablemente bien" fue **eliminada** de la presentación (slide de
  conclusiones) y nunca existió en el informe en esos términos; reemplazada por "RF gana ≈1.9 puntos
  sobre el baseline trivial... tiende a predecir casi siempre la clase mayoritaria", con la matriz de
  confusión real como evidencia. **3 revisiones:** Corrección OK (baseline real calculado desde
  `ml_randomforest_sexo.json`/`ml_knn_sexo.json`, no inventado); Coherencia OK (mismo dato en informe y
  presentación); Defensa oral OK ("62.67 % vs. 60.81 % de baseline, recall de MASCULINO=13.9 %" se dice
  en una frase).
- **D) Matriz de confusión MLP:** confirmado con datos reales que la clase 2 tiene **recall=0.0 exacto**
  (0 predicciones en 4 083 filas de prueba); agregado a informe (cuadro 1, secc. 6.1) y presentación.
  **3 revisiones:** Corrección OK (verificado directamente del JSON real, no asumido); Coherencia OK
  (mismo número en informe/presentación); Defensa oral OK ("accuracy≈39 %≈azar de 3 clases + colapso a
  no emitir nunca la clase 2").
- **E) JSON de consultas SQL:** `resultados/sql/conteo_raw_clean.json`,
  `resultados/sql/departamento_groupby.json`, `resultados/sql/estancia_minmaxavg.json`, generados por
  `scripts/offline_compute_all.py` (incluido como entregable). **3 revisiones:** Corrección OK (cubre
  COUNT raw/clean, GROUP BY departamento, MIN/MAX/AVG estancia); Coherencia OK (avg coincide exacto con
  el valor ya impreso por Spark); Defensa oral OK ("se recalculó localmente con la misma lógica DATEDIFF
  del script de Spark SQL y dio el mismo promedio, así que confirma el resultado real").
- **G) Alineación 731 vs. 365:** una frase agregada al inicio de la secc. 6 del informe explicando que
  la tabla completa llega a 731 días pero el filtro de ML usa `<365` para excluir reingresos extremos.
- **H) KNN n=60 vs. RF n≈4 083:** explicitado en informe (secc. 6.4) y presentación: no se comparan
  accuracy a accuracy como si fueran el mismo experimento.
- **I) Presentación actualizada:** slides de 3.1/3.2, 3.3/3.4, comparación y conclusiones llevan ahora
  baseline, speedup y la lectura honesta (sin rehacer el diseño ya aprobado).
- **J) Referencias:** 2 fuentes reales agregadas (Anuario Estadístico MINSA, Compendio Estadístico INEI
  cap. Salud) con URL verificada, dejando explícito que ninguna cita este archivo concreto del INEN.

**F) Limpieza de departamento:** no se tocó esta pasada (ver pendientes residuales) — es la única mejora
recomendada (no obligatoria) que quedó fuera por prioridad de tiempo.

## Lo que no se tocó (a propósito)

- Arquitectura del clúster, IPs, guion de demo en vivo (salvo la nota de pendiente sobre 3.5).
- `WebScrapingPNDA.scala` (lógica API+fallback+Parquet).
- Estructura del ELT (`CREATE DATABASE`, `egresos_raw` LOCATION parquet, CTAS `egresos_clean`).
- Semillas y parámetros ya fijados: `seed=42`, `fraction=0.3`, top-5 departamentos+OTRO, filtro
  `estancia_dias ∈ [0,365)`.
- Capturas PNG ya existentes en `informe/capturas/` (no se borró ninguna; no hizo falta una nueva porque
  las subsanaciones usan datos ya capturados en los JSON reales).
- El dataset y la pregunta de negocio de las 4 consultas originales (3.1-3.4): solo se aclararon e
  interpretaron mejor, no se cambiaron.

## Cómo explicar los resultados en la exposición (frases listas)

- **Estancia / MLP-SVM:** "Accuracy ≈39 %, casi el azar de 3 clases (33 %). Además, el MLP nunca predice
  la clase de estancias más largas — recall 0.0 exacto en esa clase. El SVM sí la predice algunas veces,
  por eso es un poco más balanceado aunque su accuracy sea casi igual."
- **Sexo / RF-KNN + baseline:** "Si uno predijera siempre FEMENINO (la clase mayoritaria), acertaría
  60.8 % de las veces. Random Forest llega a 62.67 %: una ganancia real pero chica, de menos de 2 puntos.
  La matriz de confusión lo confirma: acierta 94 % con FEMENINO pero solo 14 % con MASCULINO — tiende a
  predecir la clase mayoritaria."
- **Speedup<1:** "El nodo único fue más rápido en las 4 tareas medidas (speedup entre 0.48× y 0.72×).
  No es un error: el dataset es chico (69 190 filas, ~9 MB) frente al costo fijo de coordinar un clúster
  YARN real en VMs de 1.6 GB. Con datasets de cientos de GB el resultado se invertiría."
- **Regresión continua (RMSE/MAE/R²):** "Predecir siempre el promedio de estancia (8.12 días) daría un
  error (RMSE) de 15.44. El modelo lo baja a 14.24 — mejora real pero chica, reflejada en un R² de solo
  0.149: edad, sexo y departamento explican apenas el 15 % de la variación en cuánto dura una
  hospitalización."

## Pendientes residuales

- **Consulta 3.5 no ejecutada en Spark real:** sus métricas son un cálculo offline en Python/sklearn,
  documentado como tal. Si se quiere la versión 100 % Spark antes de la exposición, hay que levantar las
  3 VMs y correr `spark-shell --master yarn -i ml/ML_Regresion_Continua_Estancia.scala` (comando listo,
  no probado en esta pasada por VMs apagadas). Plan: levantar VMs con tiempo antes de clase, igual que
  se hace para las otras 4 consultas en `Guion_Demo_EnVivo.md`.
- **`Guion_Demo_EnVivo.md` no fue actualizado con 3.5:** si el profesor pide ver la regresión continua en
  vivo, no hay un paso-a-paso para eso todavía; se puede improvisar con el mismo patrón de las otras
  consultas (`spark-shell --master yarn -i ml/ML_Regresion_Continua_Estancia.scala`).
- **F) Limpieza de `departamento`** (normalizar variantes como "CALLAO (PROV. CONST.)"): quedó fuera de
  esta pasada por prioridad; no afecta la validez de ninguna métrica ya reportada, solo mejoraría la
  prolijidad de la tabla de `GROUP BY departamento`.
