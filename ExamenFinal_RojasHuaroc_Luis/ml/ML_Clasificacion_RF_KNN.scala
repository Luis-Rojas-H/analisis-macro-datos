// Consultas 3-4 (clasificacion, campos decimales como features): sexo del paciente a partir de edad, estancia hospitalaria y departamento, con Random Forest (nativo de Spark MLlib) y con KNN (no existe en Spark MLlib, se implementa por fuerza bruta sobre DataFrame).

import org.apache.spark.ml.feature.{StringIndexer, OneHotEncoder, VectorAssembler}
import org.apache.spark.ml.classification.RandomForestClassifier
import org.apache.spark.ml.evaluation.MulticlassClassificationEvaluator
import org.apache.spark.ml.linalg.Vector
import org.apache.spark.sql.functions._
import org.apache.spark.sql.expressions.Window

spark.sql("USE saludfinal")
// filtra filas con columnas desalineadas (comas sin escapar en LUGAR_RESIDENCIA corren el CSV y dejan SEXO/departamento nulos)
// agrupa departamento en las 5 mas frecuentes + OTRO, y muestrea el dataset (las VMs del laboratorio solo tienen 1.6GB de RAM por nodo)
val baseDF = spark.sql("""
  SELECT * FROM egresos_clean
  WHERE estancia_dias >= 0 AND estancia_dias < 365
    AND SEXO IS NOT NULL AND departamento IS NOT NULL AND edad IS NOT NULL
""")
val depTop5 = Array("LIMA", "ANCASH", "PIURA", "CAJAMARCA", "ICA")
val datosDF = baseDF
  .withColumn("departamento", when(col("departamento").isin(depTop5: _*), col("departamento")).otherwise("OTRO"))
  .sample(withReplacement = false, fraction = 0.3, seed = 42)
  .cache()
println(s"Filas usadas (muestra): ${datosDF.count()}")

val idxDepto = new StringIndexer().setInputCol("departamento").setOutputCol("depto_idx").setHandleInvalid("skip")
val ohe = new OneHotEncoder().setInputCols(Array("depto_idx")).setOutputCols(Array("depto_oh"))
val idxLabel = new StringIndexer().setInputCol("SEXO").setOutputCol("label").setHandleInvalid("skip")

val d1 = idxDepto.fit(datosDF).transform(datosDF)
val d2 = ohe.fit(d1).transform(d1)
val d3 = idxLabel.fit(d2).transform(d2)

val assembler = new VectorAssembler()
  .setInputCols(Array("edad", "estancia_dias", "depto_oh"))
  .setOutputCol("features")
val featuresDF = assembler.transform(d3).select("features", "label").withColumn("id", monotonically_increasing_id()).cache()

val Array(train, test) = featuresDF.randomSplit(Array(0.8, 0.2), seed = 42)

val evalAcc = new MulticlassClassificationEvaluator().setMetricName("accuracy")
val evalF1 = new MulticlassClassificationEvaluator().setMetricName("f1")
val evalPrec = new MulticlassClassificationEvaluator().setMetricName("weightedPrecision")
val evalRec = new MulticlassClassificationEvaluator().setMetricName("weightedRecall")

// ---------- Consulta 3: Random Forest ----------
val rf = new RandomForestClassifier().setNumTrees(15).setMaxDepth(5).setSeed(42L)
val rfModelo = rf.fit(train)
val rfPred = rfModelo.transform(test)

println(f"RandomForest -> accuracy=${evalAcc.evaluate(rfPred)}%.4f f1=${evalF1.evaluate(rfPred)}%.4f " +
  f"precision=${evalPrec.evaluate(rfPred)}%.4f recall=${evalRec.evaluate(rfPred)}%.4f")
rfPred.select("label", "prediction").coalesce(1).write.mode("overwrite").json("/resultados_final/ml_randomforest_sexo.json")

// ---------- Consulta 4: KNN (implementacion propia, Spark MLlib no trae un clasificador KNN) ----------
val k = 5
val testMuestra = test.sample(withReplacement = false, fraction = 0.1, seed = 42).limit(60)
val trainMuestra = train.sample(withReplacement = false, fraction = 0.2, seed = 42).cache()

val distanciaUDF = udf((a: Vector, b: Vector) => {
  val diff = a.toArray.zip(b.toArray).map { case (x, y) => (x - y) * (x - y) }
  math.sqrt(diff.sum)
})

val pares = testMuestra.select(col("id").as("test_id"), col("features").as("test_features"), col("label").as("test_label"))
  .crossJoin(trainMuestra.select(col("id").as("train_id"), col("features").as("train_features"), col("label").as("train_label")))
  .withColumn("distancia", distanciaUDF(col("test_features"), col("train_features")))

val ventana = Window.partitionBy("test_id").orderBy("distancia")
val vecinos = pares.withColumn("orden", row_number().over(ventana)).filter(col("orden") <= k)

val prediccionKNN = vecinos.groupBy("test_id", "test_label", "train_label")
  .agg(count("*").as("votos"))
  .withColumn("rankVotos", row_number().over(Window.partitionBy("test_id").orderBy(desc("votos"))))
  .filter(col("rankVotos") === 1)
  .select(col("test_id"), col("test_label").as("label"), col("train_label").as("prediction"))
  .cache()

println(f"KNN (k=$k, muestra=60) -> accuracy=${evalAcc.evaluate(prediccionKNN)}%.4f f1=${evalF1.evaluate(prediccionKNN)}%.4f " +
  f"precision=${evalPrec.evaluate(prediccionKNN)}%.4f recall=${evalRec.evaluate(prediccionKNN)}%.4f")
prediccionKNN.select("label", "prediction").coalesce(1).write.mode("overwrite").json("/resultados_final/ml_knn_sexo.json")

println("ML_CLASIFICACION_RF_KNN_OK")
System.exit(0)
