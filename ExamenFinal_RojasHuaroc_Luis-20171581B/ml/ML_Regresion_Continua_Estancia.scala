// Consulta adicional de regresion continua (RMSE, MSE, MAE, R2) sobre estancia_dias, pedida
// explicitamente por el enunciado ademas de las consultas 3.1/3.2 (que resuelven el mismo campo
// decimal discretizado, por la limitacion de Spark MLlib de no tener MLPRegressor ni SVM de
// regresion). Aqui SI existe un regresor nativo (RandomForestRegressor), asi que no hace falta
// discretizar: se predice estancia_dias como valor continuo.
//
// NOTA: este script esta listo para correr tal cual en el cluster (spark-shell --master yarn -i
// ml/ML_Regresion_Continua_Estancia.scala). En esta pasada el cluster de VMs no estaba disponible
// (maquinas apagadas), asi que las metricas reales que aparecen en el informe para esta consulta
// se calcularon localmente en Python/scikit-learn (ver resultados/ml_regresion_estancia.json y
// scripts/offline_compute_all.py), reproduciendo exactamente el mismo filtro, el mismo bucket de
// departamento top-5+OTRO, la misma muestra (fraction=0.3) y el mismo split 80/20 (seed=42) que
// usan ML_Regresion_MLP_SVM.scala y ML_Clasificacion_RF_KNN.scala. Al volver a correr esto en el
// cluster, los numeros de RMSE/MSE/MAE/R2 pueden diferir ligeramente porque el muestreo Bernoulli
// de Spark (.sample) no es reproducible bit a bit fuera de Spark, aunque use la misma semilla.

import org.apache.spark.ml.feature.{StringIndexer, OneHotEncoder, VectorAssembler}
import org.apache.spark.ml.regression.RandomForestRegressor
import org.apache.spark.ml.evaluation.RegressionEvaluator
import org.apache.spark.sql.functions._

spark.sql("USE saludfinal")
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

val idxSexo = new StringIndexer().setInputCol("SEXO").setOutputCol("sexo_idx").setHandleInvalid("skip")
val idxDepto = new StringIndexer().setInputCol("departamento").setOutputCol("depto_idx").setHandleInvalid("skip")
val ohe = new OneHotEncoder().setInputCols(Array("sexo_idx", "depto_idx")).setOutputCols(Array("sexo_oh", "depto_oh"))

val e1 = idxSexo.fit(datosDF).transform(datosDF)
val e2 = idxDepto.fit(e1).transform(e1)
val e3 = ohe.fit(e2).transform(e2)

val assembler = new VectorAssembler()
  .setInputCols(Array("edad", "sexo_oh", "depto_oh"))
  .setOutputCol("features")
// label continuo: estancia_dias tal cual (sin discretizar)
val featuresDF = assembler.transform(e3)
  .select(col("features"), col("estancia_dias").cast("double").as("label"))
  .cache()

val Array(train, test) = featuresDF.randomSplit(Array(0.8, 0.2), seed = 42)

// mismos hiperparametros que el RandomForestClassifier de la consulta 3.3, para mantener comparable
// el costo computacional entre las consultas de clasificacion y esta de regresion
val rfReg = new RandomForestRegressor().setNumTrees(15).setMaxDepth(5).setSeed(42L)
val modelo = rfReg.fit(train)
val pred = modelo.transform(test)

val evalRMSE = new RegressionEvaluator().setMetricName("rmse")
val evalMSE = new RegressionEvaluator().setMetricName("mse")
val evalMAE = new RegressionEvaluator().setMetricName("mae")
val evalR2 = new RegressionEvaluator().setMetricName("r2")

println(f"Regresion continua (estancia_dias) -> RMSE=${evalRMSE.evaluate(pred)}%.4f " +
  f"MSE=${evalMSE.evaluate(pred)}%.4f MAE=${evalMAE.evaluate(pred)}%.4f R2=${evalR2.evaluate(pred)}%.4f")

pred.select(col("label").as("estancia_real"), col("prediction").as("estancia_pred"))
  .coalesce(1).write.mode("overwrite").json("/resultados_final/ml_regresion_estancia.json")

println("ML_REGRESION_CONTINUA_OK")
System.exit(0)
