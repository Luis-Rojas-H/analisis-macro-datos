# -*- coding: utf-8 -*-
"""PDF didáctico de estudio/exposición — Examen Final INEN (RojasHuaroc)."""
from pathlib import Path
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
FIGS = ROOT / "figs"
OUT = ROOT / "Guia_Estudio_Exposicion_ExamenFinal.pdf"

ACCENT = (122, 31, 43)

SECTIONS = [
    {
        "title": "0. Como usar esta guia + mapa del proyecto",
        "body": [
            "Proyecto: Egresos hospitalarios del INEN.",
            "Integrantes: Luis Antonio Rojas Huaroc · Breiner Catalino Morales.",
            "Curso: CC531 A — Analisis en Macrodatos 2026-2 — Examen Final.",
            "",
            "COMO ESTUDIAR",
            "1) Lee un bloque 15-25 min y repitelo en VOZ ALTA.",
            "2) Cada seccion cierra con DOMINIO DEL TEMA (frase lista para el profesor).",
            "3) Memoriza el glosario: sigla → expansion → rol en TU cluster.",
            "4) Ensaya el guion de 12 minutos con cronometro (seccion 10).",
            "",
            "REGLA DE ORO",
            "No digas «el modelo es bueno» sin LINEA BASE.",
            "No digas «el cluster es mas rapido» si tus tablas muestran lo contrario:",
            "explica el costo fijo de YARN frente a un dataset chico (~9 MB).",
            "",
            "MAPA DEL PIPELINE",
            "PNDA/CKAN → scraping → HDFS (CSV+Parquet) → Hive Metastore + Spark SQL",
            "(saludfinal: egresos_raw → egresos_clean) → ML (MLP, SVM, RF, KNN).",
            "",
            "Piezas a demostrar: cluster Spark+HDFS · Metastore · scraping · ELT · 4 ML ·",
            "comparacion cluster vs nodo unico (tiempos + metricas).",
        ],
        "fig": "expo_elt_inen.jpg",
        "notes": True,
    },
    {
        "title": "1. Glosario de siglas (parte A: infraestructura)",
        "body": [
            "INEN = Instituto Nacional de Enfermedades Neoplasicas (hospital de cancer).",
            "PNDA = Plataforma Nacional de Datos Abiertos (portal peruano).",
            "CKAN = Comprehensive Knowledge Archive Network (software del catalogo).",
            "API = Application Programming Interface (consulta HTTP del dataset).",
            "HTTP = HyperText Transfer Protocol (descarga del CSV).",
            "CSV = Comma-Separated Values (texto tabular crudo).",
            "URL = Uniform Resource Locator (direccion del recurso).",
            "",
            "HDFS = Hadoop Distributed File System (archivos distribuidos + replicas).",
            "YARN = Yet Another Resource Negotiator (asigna contenedores CPU/RAM).",
            "NameNode = maestro HDFS: METADATOS (no guarda los bytes del CSV).",
            "DataNode = guarda bloques en disco (workers .11 y .12).",
            "ResourceManager = maestro YARN (en master).",
            "NodeManager = ejecuta contenedores en cada worker.",
            "JVM = Java Virtual Machine (cada executor Spark es una JVM).",
            "VM = Virtual Machine (VirtualBox: master / worker1 / worker2).",
            "SSH = Secure Shell (acceso remoto: ssh hadoop@192.168.56.10).",
            "RAM = memoria; aqui 1.6 GB por VM (cuello de botella real).",
            "OOM = Out Of Memory (el SO mata procesos Java si se satura).",
            "tmpfs = «disco» en RAM (/tmp); causo Disk quota exceeded en YARN.",
            "",
            "DOMINIO: «Spark LEE/ESCRIBE en HDFS; YARN reparte recursos; el NameNode",
            "solo coordina metadatos.»",
        ],
        "fig": "expo_cluster.jpg",
        "notes": True,
    },
    {
        "title": "2. Glosario de siglas (parte B: datos, SQL y ML)",
        "body": [
            "Spark = motor de computo distribuido (aqui 3.5.8 sobre YARN).",
            "RDD = Resilient Distributed Dataset (coleccion particionada, lazy).",
            "DataFrame = tabla distribuida con esquema (lo usamos en SQL/ML).",
            "SQL = Structured Query Language (CREATE TABLE / SELECT del ELT).",
            "Hive Metastore = catalogo de bases/tablas/rutas.",
            "Derby = BD embebida liviana: guarda METADATOS locales, no las 69190 filas.",
            "JDBC = Java Database Connectivity (URL jdbc:derby:...).",
            "Parquet = formato columnar comprimido (egresos_hospitalarios.parquet).",
            "Warehouse = directorio HDFS de tablas gestionadas (spark.sql.warehouse.dir).",
            "",
            "ELT = Extract-Load-Transform (nuestro flujo).",
            "ETL = Extract-Transform-Load (contraste: transforma ANTES de cargar).",
            "ML / MLlib = Machine Learning / biblioteca ML de Spark.",
            "MLP = Multilayer Perceptron (red neuronal feed-forward) — consulta 3.1.",
            "SVM = Support Vector Machine — consulta 3.2.",
            "LinearSVC = SVM lineal BINARIA en MLlib.",
            "OneVsRest / OvR = un clasificador binario por clase (extiende a 3 clases).",
            "RF = Random Forest (ensamble de arboles) — consulta 3.3.",
            "KNN = K-Nearest Neighbors (voto de k vecinos) — consulta 3.4 propia.",
            "F1 = media armonica de Precision y Recall.",
            "RMSE/MSE/MAE/R2 = metricas de REGRESION (teoria; aqui discretizamos).",
            "LBFGS = optimizador del MLP (perdida 1.111 → 1.061).",
            "UUID / UBIGEO = id unico / codigo geografico Peru (columnas del CSV).",
            "",
            "Speedup S = T_nodo / T_cluster. Si S < 1, el cluster fue MAS LENTO.",
            "",
            "DOMINIO: «Derby no guarda egresos; guarda el mapa. Los datos viven en Parquet/HDFS.»",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "3. Dataset INEN — numeros y calidad",
        "body": [
            "Dataset: Listado de egresos hospitalarios Ene 2022 – Nov 2026.",
            "Organizacion: INEN · Categoria PNDA: Salud · Licencia ODC-BY.",
            "Publicado 2024-06-26 · actualizado 2026-12-03 (muy reciente).",
            "Tamano: 69 190 filas · 10 columnas · 8 944 098 bytes (~8.94 MB).",
            "",
            "Columnas crudas: N°, UUID, HISTORIA, SEXO, EDAD, FECHA_INGRESO,",
            "FECHA_EGRESO, UBIGEO_LUGAR_RESIDENCIA, LUGAR_RESIDENCIA, FECHA_CORTE.",
            "",
            "Derivadas en ELT:",
            "• estancia_dias = dias ingreso→egreso (0..731; promedio 7.88).",
            "• departamento = primer token de LUGAR_RESIDENCIA (DEP-PROV-DIST).",
            "",
            "EJEMPLO MEMORIZABLE",
            "SEXO=FEMENINO, EDAD=95, ingreso 20230105, egreso 20230112",
            "→ estancia_dias = 7 · departamento = LIMA (de « LIMA-HUAURA-HUACHO»).",
            "",
            "CALIDAD (cierra huecos orales)",
            "• 222 filas con ingreso < ene-2022: filtro publico es por EGRESO; no se borraron.",
            "• 14 889 filas comparten HISTORIA (reingresos).",
            "• Comas mal escapadas → nulos; ML filtra WHERE ... IS NOT NULL.",
            "• Lima domina residencias (~39 055).",
            "",
            "DOMINIO: «Cada fila es un episodio de hospitalizacion, no un paciente unico.»",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "4. Cluster + Hive Metastore + problemas reales",
        "body": [
            "Topologia: master 192.168.56.10 · worker1 .11 · worker2 .12.",
            "Red solo-anfitrion 192.168.56.0/24 · Ubuntu 26.04.1 LTS · Hadoop 3.3.6 ·",
            "Java 11 · Spark 3.5.8 · usuario hadoop.",
            "",
            "MASTER: NameNode (9000), ResourceManager, cliente spark-shell, Metastore Derby.",
            "WORKERS: DataNode (9866), NodeManager, executor Spark.",
            "Replica HDFS factor 2 entre workers.",
            "",
            "spark.master=yarn · deployMode=client · warehouse en HDFS · executor 512m.",
            "",
            "PROBLEMA REAL (muestra dominio)",
            "YARN usaba /tmp (tmpfs ~822 MB en RAM) → Disk quota exceeded.",
            "Solucion: yarn.nodemanager.local-dirs → disco real",
            "/home/hadoop/hadoop_data/yarn-nm-local.",
            "Ademas: spark.yarn.archive sube jars una vez (~300 MB).",
            "",
            "NODO UNICO: en worker2 se detienen DN/NM; --master local[2];",
            "warehouse_nodo1 separado. HDFS sigue siendo el cluster; cambia el COMPUTO.",
            "",
            "Metastore: Derby embebido + enableHiveSupport(). Verificacion:",
            "CREATE DATABASE saludfinal · SHOW DATABASES → default | saludfinal.",
            "",
            "Salud del cluster: jps · hdfs dfsadmin -report (Live datanodes 2) · yarn node -list.",
            "",
            "DOMINIO: «Sin Metastore solo hay archivos; con Metastore hay tablas SQL reutilizables.»",
        ],
        "fig": "expo_cluster.jpg",
        "notes": True,
    },
    {
        "title": "5. Web Scraping + ELT (Extract-Load-Transform)",
        "body": [
            "SCRAPING (Extract automatizado, sin CSV a mano)",
            "1) API CKAN package_show → URL del CSV mas reciente.",
            "2) Si API falla (firewall): FALLBACK a URL conocida (documentado).",
            "3) HttpURLConnection → hdfs:///raw/salud/egresos_hospitalarios.csv",
            "4) spark.read.csv → Parquet hdfs:///raw/salud/egresos_hospitalarios.parquet",
            "",
            "Evidencia real: 8944098 bytes · 69190 filas · WEB_SCRAPING_OK.",
            "",
            "ELT vs ETL",
            "ETL = transformar ANTES de cargar. ELT = cargar crudo y transformar EN Spark.",
            "",
            "LOAD: CREATE TABLE egresos_raw USING PARQUET LOCATION '...'",
            "(registra esquema; no mueve bytes).",
            "TRANSFORM: CREATE TABLE egresos_clean AS SELECT ...",
            "(estancia_dias + departamento; 69190 filas).",
            "",
            "DOMINIO: «Extract=scraping; Load=egresos_raw; Transform=egresos_clean.»",
            "DOMINIO: «El fallback no es trampa: es resiliencia cuando CKAN no responde.»",
        ],
        "fig": "expo_elt_inen.jpg",
        "notes": True,
    },
    {
        "title": "6. Machine Learning — 4 consultas y lectura honesta",
        "body": [
            "DECISIONES DE DISENO",
            "MLlib NO trae MLP/SVM de regresion → se discretizo estancia en 3 cuantiles",
            "(bajo/medio/alto) y se clasifico.",
            "MLlib NO trae KNN → implementacion propia (crossJoin + distancia + Window, k=5).",
            "Muestra 30% = 20 829 filas (misma semilla en cluster y nodo) por RAM 1.6 GB.",
            "",
            "3.1 MLP [7,4,3] — predecir rango de estancia con edad/sexo/depto",
            "Accuracy 0.3948 · F1 0.3202 · Prec 0.2860 · Rec 0.3948",
            "→ apenas sobre azar (~33%). Falta senal CLINICA en el dataset.",
            "Perdida LBFGS: 1.111 → 1.061 (poco aprendizaje estructural).",
            "",
            "3.2 SVM + OneVsRest (misma etiqueta)",
            "Accuracy 0.3872 · F1 0.3353 → mismo limite de senal, no «algoritmo malo».",
            "",
            "3.3 Random Forest — predecir SEXO (edad + estancia + depto)",
            "15 arboles, depth 5 · Accuracy 0.6267 · F1 0.5470",
            "LINEA BASE ~61% FEMENINO → lift de ~2 puntos (modesto, di la verdad).",
            "",
            "3.4 KNN propio k=5 (60 test x 4166 train por costo crossJoin)",
            "Accuracy 0.6000 · F1 0.5835 → comparable a RF; n_test=60 no es 1:1 con RF.",
            "",
            "3.5 RandomForestRegressor CONTINUO (Luis_2) — RMSE/MSE/MAE/R2 del enunciado",
            "RMSE 14.24 · MAE 7.74 · R2 0.149 · (std test ≈15.44 si predijeras la media).",
            "Metricas offline sklearn equivalentes; .scala listo para Spark en el cluster.",
            "",
            "Matrices: MLP recall clase alta = 0.0 · RF sexo recall MASCULINO ≈13.9 %.",
            "Baseline RF: 60.81 % mayoria → modelo 62.67 % (lift ≈1.9 pts).",
            "",
            "Metricas de clasificacion IDENTICAS cluster ↔ nodo. Cambia el TIEMPO.",
            "",
            "DOMINIO: «No sobrevender. Baseline + matrices + R2 bajo = senal demografica debil.»",
        ],
        "fig": "expo_lectura_metricas.jpg",
        "notes": True,
    },
    {
        "title": "7. Metricas + comparacion cluster vs nodo + speedup",
        "body": [
            "CLASIFICACION",
            "Accuracy = aciertos / total.",
            "Precision = VP/(VP+FP) — de lo predicho positivo, ¿cuanto era cierto?",
            "Recall = VP/(VP+FN) — de los positivos reales, ¿cuantos hallé?",
            "F1 = 2PR/(P+R).",
            "",
            "REGRESION (teoria del curso)",
            "MSE = media (y-yhat)^2 · RMSE = sqrt(MSE) · MAE = media |y-yhat|",
            "R2 = 1 - SSres/SStot.",
            "",
            "TIEMPOS REALES (segundos)",
            "Scraping: cluster 259 · nodo 186",
            "ELT: cluster 387 · nodo 186",
            "MLP+SVM: cluster 726 · nodo 352",
            "RF+KNN: cluster 633 · nodo 306",
            "En TODOS gana el nodo unico → Speedup S = T_nodo/T_cluster ≈ 0.48×–0.72× (< 1).",
            "",
            "POR QUE (20 segundos orales)",
            "1) Dato ~9 MB / ML ~21k filas: poco trabajo util por nodo.",
            "2) Overhead YARN: contenedores, JVMs, red entre 3 VMs en UN PC fisico.",
            "3) RAM 1.6 GB → riesgo OOM / thrashing.",
            "Se invertiria con cientos de GB y mas recursos reales.",
            "",
            "DOMINIO: «Nodo mas rapido no es fracaso: es la leccion correcta a pequena escala.»",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "8. Teoria puente (MapReduce / Spark) para preguntas",
        "body": [
            "MapReduce: Map (k1,v1)→lista(k2,v2) · Shuffle/Sort · Reduce (k2, lista).",
            "Combiner = mini-reduce local (opcional, menos red).",
            "En Spark: map/flatMap ≈ Map; reduceByKey ≈ Reduce+combine.",
            "Prefiere reduceByKey a groupByKey.",
            "",
            "HDFS: bloques + replicas; NameNode=metadatos; DataNode=bytes.",
            "",
            "Spark: transformaciones LAZY; ACCIONES disparan el DAG.",
            "Narrow (sin shuffle) vs Wide (shuffle: reduceByKey, join, ...).",
            "Driver orquesta; executors ejecutan tasks.",
            "",
            "AUTOEVALUACION: define shuffle; dibuja NameNode vs DataNode;",
            "explica por que nada corre hasta una accion.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "9. Guion 12 min + preguntas dificiles",
        "body": [
            "GUION",
            "0-1 min: jps + HDFS + YARN — «cluster real, 2 DataNodes vivos».",
            "1-4: lanza scraping en vivo; mientras: INEN, 69190, CKAN+fallback.",
            "4-6: SHOW DATABASES + SELECT clean — Metastore + ELT.",
            "6-9: tabla ML — estancia ~0.39; sexo RF 0.63 vs baseline 0.61; KNN propio.",
            "9-11: tiempos — S<1 por overhead YARN.",
            "11-12: cierre — pipeline reproducible; metricas iguales; tiempos distintos.",
            "Si piden ML en vivo: RF en local[2] en worker2 (~5 min).",
            "",
            "PREGUNTAS Y RESPUESTAS MODELO",
            "P: ¿Por que no regresion de estancia? R: MLlib sin MLP/SVM regressor;",
            "discretizamos 3 cuantiles (derivacion del enunciado).",
            "P: ¿0.39 es malo? R: casi azar; demografia no predice estancia clinica.",
            "P: ¿62% RF es bueno? R: solo +2 pts sobre mayoria ~61%; lift modesto.",
            "P: ¿KNN con 60 test? R: crossJoin O(n·m); VMs 1.6 GB obligan a acotar.",
            "P: ¿Fallo scraping por fallback? R: no; resiliencia; bytes=archivo oficial.",
            "P: ¿Donde esta Hive? R: Metastore Derby + warehouse HDFS; sin HiveServer2.",
            "P: ¿Metricas iguales? R: misma muestra, hiperparams y semilla.",
            "",
            "DOMINIO: practicar estas 7 respuestas sin mirar el papel.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "10. Checklist + autoevaluacion + mensaje unico",
        "body": [
            "CHECKLIST PRE-EXPO",
            "[ ] 3 VMs encendidas; SSH responde",
            "[ ] Live datanodes (2) y 2 nodos YARN RUNNING",
            "[ ] saludfinal.egresos_clean = 69190",
            "[ ] Scraping listo para spark-shell -i",
            "[ ] Slides con tabla ML y tabla tiempos",
            "[ ] Frases de linea base y speedup < 1 ensayadas",
            "[ ] Informe PDF a mano",
            "",
            "AUTOEVALUACION (sin mirar)",
            "1) Expande: HDFS, YARN, ELT, MLP, SVM, KNN, PNDA, CKAN, INEN.",
            "2) Dibuja master vs workers con demonios.",
            "3) Metastore vs warehouse.",
            "4) Ejemplo paciente 95 anos → estancia 7, LIMA.",
            "5) Las 4 accuracies + baseline de sexo.",
            "6) Por que S<1 en 20 segundos.",
            "7) Que resolviste con yarn.nodemanager.local-dirs.",
            "",
            "MENSAJE UNICO PARA RECORDAR",
            "Pipeline real Salud→PNDA→HDFS→Hive/Spark SQL→MLlib.",
            "Estancia casi no se predice con demografia; sexo apenas supera la mayoria.",
            "Nodo unico fue mas rapido: dato chico vs costo YARN.",
            "Eso no es debilidad: es DOMINIO DEL TEMA.",
            "",
            "Archivos clave: scala/WebScrapingPNDA.scala · sparksql/ELT_*.scala ·",
            "ml/ML_*.scala · resultados/*.json · informe/ · presentacion/ · Guion_Demo_EnVivo.md",
        ],
        "fig": None,
        "notes": True,
        "extra_notes": True,
    },
]


class StudyPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 6, "CC531 Final INEN — Estudio + exposicion  |  zonas NOTAS", align="L")
        self.ln(8)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-12)
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 8, f"pag. {self.page_no()}", align="C")


def add_note_box(pdf: StudyPDF, lines: int = 8, title: str = "NOTAS / dudas / dibujo"):
    pdf.ln(3)
    pdf.set_fill_color(248, 246, 242)
    pdf.set_draw_color(160, 140, 120)
    pdf.set_font("ArialUni", "B", 9)
    pdf.set_text_color(100, 70, 50)
    y0 = pdf.get_y()
    box_h = 6 + lines * 7
    if y0 + box_h > pdf.h - 18:
        pdf.add_page()
        y0 = pdf.get_y()
    x = pdf.l_margin
    w = pdf.epw
    pdf.rect(x, y0, w, box_h, style="DF")
    pdf.set_xy(x + 2, y0 + 1.5)
    pdf.cell(w - 4, 5, title)
    pdf.set_draw_color(200, 190, 180)
    for i in range(lines):
        yy = y0 + 8 + i * 7
        pdf.line(x + 4, yy, x + w - 4, yy)
    pdf.set_y(y0 + box_h + 3)
    pdf.set_text_color(0, 0, 0)
    pdf.set_draw_color(0, 0, 0)


def put_paragraphs(pdf: StudyPDF, lines):
    for line in lines:
        if not line:
            pdf.ln(2)
            continue
        upper_heads = (
            "COMO ESTUDIAR",
            "REGLA DE ORO",
            "MAPA DEL PIPELINE",
            "DOMINIO:",
            "EJEMPLO MEMORIZABLE",
            "CALIDAD",
            "PROBLEMA REAL",
            "NODO UNICO",
            "SCRAPING",
            "ELT vs ETL",
            "LOAD:",
            "TRANSFORM:",
            "DECISIONES DE DISENO",
            "LINEA BASE",
            "CLASIFICACION",
            "REGRESION",
            "TIEMPOS REALES",
            "POR QUE",
            "GUION",
            "PREGUNTAS",
            "CHECKLIST",
            "AUTOEVALUACION",
            "MENSAJE UNICO",
            "MASTER:",
            "WORKERS:",
        )
        is_head = any(line.startswith(h) for h in upper_heads) or (
            line.isupper() and len(line) < 40
        )
        is_bullet = line.startswith("•") or line.startswith("[ ]") or line.startswith("P:")
        if is_head:
            pdf.set_font("ArialUni", "B", 10)
            pdf.set_text_color(*ACCENT)
            pdf.multi_cell(pdf.epw, 5, line)
            pdf.set_text_color(0, 0, 0)
        elif line.startswith("Accuracy") or line.startswith("→") or "0.39" in line[:20]:
            pdf.set_font("ArialUni", "", 10)
            pdf.multi_cell(pdf.epw, 5, line)
        elif is_bullet:
            pdf.set_font("ArialUni", "", 10)
            pdf.multi_cell(pdf.epw, 5, line)
        else:
            pdf.set_font("ArialUni", "", 10)
            pdf.multi_cell(pdf.epw, 5, line)


def add_figure(pdf: StudyPDF, name: str, caption: str):
    path = FIGS / name
    if not path.exists():
        pdf.set_font("ArialUni", "I", 9)
        pdf.multi_cell(pdf.epw, 5, f"[Figura no encontrada: {name}]")
        return
    pdf.ln(2)
    need = 75
    if pdf.get_y() + need > pdf.h - 20:
        pdf.add_page()
    pdf.image(str(path), w=pdf.epw)
    pdf.set_font("ArialUni", "I", 8)
    pdf.set_text_color(80, 80, 80)
    pdf.multi_cell(pdf.epw, 4, caption)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(1)


def main():
    pdf = StudyPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(14, 16, 14)
    pdf.set_auto_page_break(auto=True, margin=16)

    font = Path(r"C:\Windows\Fonts\arial.ttf")
    bold = Path(r"C:\Windows\Fonts\arialbd.ttf")
    italic = Path(r"C:\Windows\Fonts\ariali.ttf")
    pdf.add_font("ArialUni", "", str(font))
    pdf.add_font("ArialUni", "B", str(bold if bold.exists() else font))
    pdf.add_font("ArialUni", "I", str(italic if italic.exists() else font))

    # Cover
    pdf.add_page()
    pdf.set_fill_color(*ACCENT)
    pdf.rect(0, 0, 210, 48, style="F")
    pdf.set_xy(pdf.l_margin, 10)
    pdf.set_font("ArialUni", "B", 17)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(pdf.epw, 8, "Guia de estudio y exposicion", align="C")
    pdf.set_x(pdf.l_margin)
    pdf.set_font("ArialUni", "", 12)
    pdf.multi_cell(pdf.epw, 6, "Egresos hospitalarios del INEN — Examen Final CC531", align="C")
    pdf.set_x(pdf.l_margin)
    pdf.set_font("ArialUni", "", 10)
    pdf.multi_cell(pdf.epw, 5, "Rojas Huaroc · Morales · 2026-2", align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(pdf.l_margin, 56)
    pdf.set_font("ArialUni", "", 11)
    pdf.multi_cell(
        pdf.epw,
        6,
        "Material didactico para ESTUDIAR y para la ORAL (≤12 min).\n"
        "Incluye: definiciones, expansion de TODAS las siglas usadas en el trabajo,\n"
        "diagramas, metricas reales, linea base, speedup < 1 y banco de preguntas.\n"
        "Companion: Guia_Estudio_Exposicion_ExamenFinal.md (version extendida).",
    )
    pdf.ln(3)
    pdf.set_font("ArialUni", "B", 11)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(pdf.epw, 6, "Indice")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("ArialUni", "", 10)
    for i, sec in enumerate(SECTIONS):
        pdf.multi_cell(pdf.epw, 5, f"{i}. {sec['title']}")

    add_note_box(pdf, lines=5, title="NOTAS — fecha expo / quien habla cada bloque")

    for sec in SECTIONS:
        pdf.add_page()
        pdf.set_xy(pdf.l_margin, pdf.t_margin + 2)
        pdf.set_fill_color(*ACCENT)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("ArialUni", "B", 11)
        # truncate title if needed for one line
        title = sec["title"]
        if len(title) > 78:
            title = title[:75] + "..."
        pdf.cell(pdf.epw, 9, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(3)
        pdf.set_x(pdf.l_margin)
        put_paragraphs(pdf, sec["body"])
        if sec.get("fig"):
            pdf.set_x(pdf.l_margin)
            add_figure(pdf, sec["fig"], f"Figura — {sec['title']}")
        if sec.get("notes"):
            add_note_box(pdf, lines=8 if sec.get("extra_notes") else 6)
        if sec.get("extra_notes"):
            add_note_box(pdf, lines=10, title="NOTAS — simulacro oral / respuestas de memoria")

    # Blank practice page
    pdf.add_page()
    pdf.set_font("ArialUni", "B", 14)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(pdf.epw, 8, "Hoja libre — simulacro de exposicion")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("ArialUni", "", 10)
    pdf.multi_cell(
        pdf.epw,
        5,
        "Cronometra 12 min. Escribe el guion condensado y las 4 accuracies de memoria.",
    )
    add_note_box(pdf, lines=20, title="SIMULACRO 12 MIN")

    pdf.output(str(OUT))
    print(f"OK {OUT}")
    print(f"pages={pdf.page_no()} bytes={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
