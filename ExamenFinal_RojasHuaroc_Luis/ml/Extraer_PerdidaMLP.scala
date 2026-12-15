// Extrae el historial real de perdida (objectiveHistory) del entrenamiento de Multilayer Perceptron, para el grafico de perdida del informe.

import org.apache.spark.ml.feature.{StringIndexer, OneHotEncoder, VectorAssembler}
import org.apache.spark.ml.classification.MultilayerPerceptronClassifier
import org.apache.spark.ml.linalg.Vector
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

val cuantiles = datosDF.stat.approxQuantile("estancia_dias", Array(0.33, 0.66), 0.01)
val etiquetadoDF = datosDF.withColumn("rango_estancia",
  when(col("estancia_dias") < cuantiles(0), "bajo")
    .when(col("estancia_dias") < cuantiles(1), "medio")
    .otherwise("alto"))

val idxSexo = new StringIndexer().setInputCol("SEXO").setOutputCol("sexo_idx").setHandleInvalid("skip")
val idxDepto = new StringIndexer().setInputCol("departamento").setOutputCol("depto_idx").setHandleInvalid("skip")
val ohe = new OneHotEncoder().setInputCols(Array("sexo_idx", "depto_idx")).setOutputCols(Array("sexo_oh", "depto_oh"))
val idxLabel = new StringIndexer().setInputCol("rango_estancia").setOutputCol("label").setHandleInvalid("skip")

val e1 = idxSexo.fit(etiquetadoDF).transform(etiquetadoDF)
val e2 = idxDepto.fit(e1).transform(e1)
val e3 = ohe.fit(e2).transform(e2)
val e4 = idxLabel.fit(e3).transform(e3)

val assembler = new VectorAssembler().setInputCols(Array("edad", "sexo_oh", "depto_oh")).setOutputCol("features")
val featuresDF = assembler.transform(e4).select("features", "label").cache()
val tamanoVector = featuresDF.select("features").first().getAs[Vector](0).size

val mlp = new MultilayerPerceptronClassifier()
  .setLayers(Array(tamanoVector, 4, 3)).setSeed(42L).setMaxIter(20)
val modelo = mlp.fit(featuresDF)

val historial = modelo.summary.objectiveHistory
println("PERDIDA_HISTORIAL_INICIO")
historial.zipWithIndex.foreach { case (v, i) => println(s"$i,$v") }
println("PERDIDA_HISTORIAL_FIN")
System.exit(0)
