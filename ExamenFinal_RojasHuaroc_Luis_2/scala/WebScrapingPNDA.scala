// Web scraping automatizado: consulta la API CKAN de la PNDA, ubica el CSV mas reciente de egresos hospitalarios (INEN), lo descarga y lo guarda como Parquet en HDFS.

import java.net.{URL, HttpURLConnection}
import java.io.{BufferedReader, InputStreamReader}
import com.fasterxml.jackson.databind.ObjectMapper
import org.apache.hadoop.fs.{FileSystem, Path}
import org.apache.hadoop.conf.Configuration

val datasetId = "listado-de-egresos-hospitalarios-enero-2022-noviembre-2026-%E2%80%93-instituto-nacional-de"
val apiUrl = s"https://www.datosabiertos.gob.pe/api/3/action/package_show?id=$datasetId"
val urlRespaldoDirecta = "https://www.datosabiertos.gob.pe/sites/default/files/Listado_pacientes_egresados_hospitalizacion_ene2022_nov2026.csv"

def leerUrl(urlStr: String): String = {
  val conn = new URL(urlStr).openConnection().asInstanceOf[HttpURLConnection]
  conn.setRequestProperty("User-Agent", "PNDA-ScrapingAcademico-CC531/1.0")
  conn.setConnectTimeout(15000)
  conn.setReadTimeout(60000)
  val reader = new BufferedReader(new InputStreamReader(conn.getInputStream, "UTF-8"))
  val sb = new StringBuilder
  var line = reader.readLine()
  while (line != null) { sb.append(line); line = reader.readLine() }
  reader.close()
  sb.toString()
}

val mapper = new ObjectMapper()
val urlRecurso: String = try {
  val json = leerUrl(apiUrl)
  val root = mapper.readTree(json)
  val recursos = root.get("result").get("resources")
  var encontrada = ""
  val it = recursos.elements()
  while (it.hasNext && encontrada.isEmpty) {
    val r = it.next()
    if (r.get("format").asText().equalsIgnoreCase("CSV")) encontrada = r.get("url").asText()
  }
  if (encontrada.nonEmpty) encontrada else urlRespaldoDirecta
} catch {
  case e: Exception =>
    println(s"No se pudo consultar la API de CKAN (${e.getMessage}), uso la URL de respaldo conocida.")
    urlRespaldoDirecta
}

println(s"URL del recurso a descargar: $urlRecurso")

val conexionDescarga = new URL(urlRecurso).openConnection().asInstanceOf[HttpURLConnection]
conexionDescarga.setRequestProperty("User-Agent", "PNDA-ScrapingAcademico-CC531/1.0")
conexionDescarga.setConnectTimeout(15000)
conexionDescarga.setReadTimeout(120000)
val entrada = conexionDescarga.getInputStream

val hadoopConf = new Configuration()
val fs = FileSystem.get(hadoopConf)
val rutaCruda = new Path("/raw/salud/egresos_hospitalarios.csv")
val salida = fs.create(rutaCruda, true)
val buffer = new Array[Byte](8192)
var leidos = entrada.read(buffer)
var total = 0L
while (leidos != -1) {
  salida.write(buffer, 0, leidos)
  total += leidos
  leidos = entrada.read(buffer)
}
entrada.close()
salida.close()
println(s"Descargados $total bytes a hdfs://$rutaCruda")

val crudoDF = spark.read
  .option("header", "true")
  .option("encoding", "windows-1252")
  .csv("/raw/salud/egresos_hospitalarios.csv")

println(s"Filas leidas del CSV extraido: ${crudoDF.count()}")
crudoDF.write.mode("overwrite").parquet("/raw/salud/egresos_hospitalarios.parquet")
println("WEB_SCRAPING_OK")
System.exit(0)
