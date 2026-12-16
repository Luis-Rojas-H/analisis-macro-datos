// Consultas 1-2 (campos decimales, "regresion"): Spark MLlib no tiene MLPRegressor ni SVM de regresion, asi que la estancia hospitalaria (decimal, derivada en el ELT) se discretiza en rangos ordenados y se resuelve como clasificacion con Multilayer Perceptron y con SVM (via OneVsRest, porque LinearSVC es binario).

import org.apache.spark.ml.feature.{StringIndexer, OneHotEncoder, VectorAssembler}
import org.apache.spark.ml.classification.{MultilayerPerceptronClassifier, LinearSVC, OneVsRest}
import org.apache.spark.ml.evaluation.MulticlassClassificationEvaluator
import org.apache.spark.ml.linalg.Vector
import org.apache.spark.sql.functions._

spark.sql("USE saludfinal")
// filtra filas con columnas desalineadas (comas sin escapar en LUGAR_RESIDENCIA corren el CSV y dejan SEXO/departamento nulos)
// agrupa departamento en las 5 mas frecuentes + OTRO, para no disparar el tamano del vector one-hot
// muestrea el dataset (las VMs del laboratorio solo tienen 1.6GB de RAM por nodo)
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

val cuantiles = datosDF.stat.approxQuantile("estancia_dias", Array(0.33, 0.66), 0.01)
val q1 = cuantiles(0)
val q2 = cuantiles(1)
println(s"Cortes de estancia (dias): bajo < $q1 <= medio < $q2 <= alto")

val etiquetadoDF = datosDF.withColumn("rango_estancia",
  when(col("estancia_dias") < q1, "bajo")
    .when(col("estancia_dias") < q2, "medio")
    .otherwise("alto"))

val idxSexo = new StringIndexer().setInputCol("SEXO").setOutputCol("sexo_idx").setHandleInvalid("skip")
val idxDepto = new StringIndexer().setInputCol("departamento").setOutputCol("depto_idx").setHandleInvalid("skip")
val ohe = new OneHotEncoder().setInputCols(Array("sexo_idx", "depto_idx")).setOutputCols(Array("sexo_oh", "depto_oh"))
val idxLabel = new StringIndexer().setInputCol("rango_estancia").setOutputCol("label").setHandleInvalid("skip")

val ensamblado = idxSexo.fit(etiquetadoDF).transform(etiquetadoDF)
val ensamblado2 = idxDepto.fit(ensamblado).transform(ensamblado)
val ensamblado3 = ohe.fit(ensamblado2).transform(ensamblado2)
val ensamblado4 = idxLabel.fit(ensamblado3).transform(ensamblado3)

val assembler = new VectorAssembler()
  .setInputCols(Array("edad", "sexo_oh", "depto_oh"))
  .setOutputCol("features")
val featuresDF = assembler.transform(ensamblado4).select("features", "label").cache()

val tamanoVector = featuresDF.select("features").first().getAs[Vector](0).size
println(s"Tamano del vector de caracteristicas: $tamanoVector")

val Array(train, test) = featuresDF.randomSplit(Array(0.8, 0.2), seed = 42)

// ---------- Consulta 1: Multilayer Perceptron ----------
val capas = Array(tamanoVector, 4, 3)
val mlp = new MultilayerPerceptronClassifier()
  .setLayers(capas).setSeed(42L).setMaxIter(20)
val mlpModelo = mlp.fit(train)
val mlpPred = mlpModelo.transform(test)

val evalAcc = new MulticlassClassificationEvaluator().setMetricName("accuracy")
val evalF1 = new MulticlassClassificationEvaluator().setMetricName("f1")
val evalPrec = new MulticlassClassificationEvaluator().setMetricName("weightedPrecision")
val evalRec = new MulticlassClassificationEvaluator().setMetricName("weightedRecall")

println(f"MLP  -> accuracy=${evalAcc.evaluate(mlpPred)}%.4f f1=${evalF1.evaluate(mlpPred)}%.4f " +
  f"precision=${evalPrec.evaluate(mlpPred)}%.4f recall=${evalRec.evaluate(mlpPred)}%.4f")
mlpPred.select("label", "prediction").coalesce(1).write.mode("overwrite").json("/resultados_final/ml_mlp_estancia.json")

// ---------- Consulta 2: SVM (OneVsRest sobre LinearSVC, porque LinearSVC es binario) ----------
val svmBase = new LinearSVC().setMaxIter(15)
val svmMulticlase = new OneVsRest().setClassifier(svmBase)
val svmModelo = svmMulticlase.fit(train)
val svmPred = svmModelo.transform(test)

println(f"SVM  -> accuracy=${evalAcc.evaluate(svmPred)}%.4f f1=${evalF1.evaluate(svmPred)}%.4f " +
  f"precision=${evalPrec.evaluate(svmPred)}%.4f recall=${evalRec.evaluate(svmPred)}%.4f")
svmPred.select("label", "prediction").coalesce(1).write.mode("overwrite").json("/resultados_final/ml_svm_estancia.json")

println("ML_REGRESION_MLP_SVM_OK")
System.exit(0)
