# -*- coding: utf-8 -*-
"""Genera PDF de estudio para tablet: notas, figuras y referencias."""
from pathlib import Path
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
FIGS = ROOT / "figs"
OUT = ROOT / "Guia_Estudio_Examen_Final_CC531_TABLET.pdf"

# --- Contenido revisado (3 pases: cobertura examen, claridad tablet, huecos ML/dengue) ---

SECTIONS = [
    {
        "title": "Portada y cómo usar esta guía",
        "body": [
            "CC531 A — Análisis en Macrodatos 2026-2 · Examen Final",
            "Guía de estudio para tablet (con espacios de notas).",
            "",
            "CÓMO ESTUDIAR CON ESTE PDF",
            "1. Lee un bloque (10–20 min).",
            "2. Mira la figura y repite el diagrama en voz alta.",
            "3. Escribe en NOTAS lo que no salió de memoria.",
            "4. Responde la autoevaluación sin mirar.",
            "",
            "PRIORIDAD: estudiar primero la seccion del examen 2026-1 (6 preguntas de teoria).",
            "Fuente: Examen Final 2026-1-p1 (1).pdf — mismo formato dibujar+describir.",
            "Parte 1 teoria (6 pts, hoja) + Parte 2 proyecto clúster+ELT+ML (14 pts).",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "0. Mapa del examen (qué debes demostrar)",
        "body": [
            "PARTE 1 — Teoría: MapReduce, HDFS, Spark (RDD/lazy/acciones), Spark SQL/Metastore,",
            "métricas ML, speedup. Responde con definición + dibujo + ejemplo mínimo.",
            "",
            "PARTE 2 — Proyecto:",
            "• Clúster Spark+HDFS: 1 maestro (NameNode+Spark Master) y ≥2 esclavos (DataNode+Worker).",
            "• Misma carga en clúster vs VM de un solo nodo.",
            "• Dataset SALUD PNDA único del grupo; citar fuente, fecha y papers.",
            "• Scraping automatizado PNDA → Parquet en HDFS (sin bajar CSV a mano).",
            "• ELT: Extract → Load → Transform con Spark SQL + BD lógica (Hive Metastore).",
            "• ML: MLP y SVM (campos decimales); Random Forest y KNN (clasificación).",
            "• Tablas Accuracy/Precision/Recall/F1 y RMSE/MSE/MAE/R²; speedup; htop; pérdida.",
            "• Informe + presentación ≤12 min + demo en vivo del clúster.",
            "",
            "Orden: PRIMERO las 6 del 2026-1 → MapReduce → HDFS → Spark → SQL → ELT → ML → speedup.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "A. Examen 2026-1 — las 6 preguntas (PRIORIDAD)",
        "body": [
            "Fuente: Examen Final 2026-1-p1 (1).pdf — Parte 1 Teoria.",
            "Patron: GRAFICAR + DESCRIBIR segun lo visto en clase. Ensaya en hoja ≤8 min c/u.",
            "",
            "1) Componentes de la interfaz de programacion de Spark SQL.",
            "2) Stack de ML Michelangelo de Uber.",
            "3) Limitaciones de MapReduce Hadoop y como las soluciona Spark.",
            "4) Integracion de Spark con datos de transmision (streaming).",
            "5) Principales puntos clave de la interfaz de programacion de Spark.",
            "6) Como trabaja Spark para procesar Streaming (describir + graficar).",
            "",
            "Regla de hoja: diagrama grande + 4 a 6 bullets + un ejemplo minimo.",
            "AUTOEVALUACION: escribe las 6 de memoria sin abrir el PDF.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "B. Spark SQL — interfaz (preg. 1 del 2026-1)",
        "body": [
            "Dibujo de abajo hacia arriba:",
            "Data Sources (Parquet, JDBC, Hive, CSV) → Tungsten → Catalyst Optimizer →",
            "Catalog/Metastore → DataFrame API y spark.sql → SparkSession.",
            "",
            "SparkSession = punto de entrada. SQL textual y API DataFrame son equivalentes.",
            "Catalyst optimiza el plan. Metastore recuerda tablas y LOCATION en HDFS.",
            "Ejemplo: read.parquet → createOrReplaceTempView → spark.sql SELECT COUNT.",
            "",
            "AUTOEVALUACION: dibuja 5 capas; define Catalyst en una frase.",
        ],
        "fig": "fig_spark_sql_api.jpg",
        "notes": True,
    },
    {
        "title": "C. Michelangelo Uber (preg. 2 del 2026-1)",
        "body": [
            "Idea: plataforma ML de Uber de punta a punta (no solo un notebook).",
            "",
            "Capas tipicas de clase:",
            "Datos: HDFS, Kafka, Cassandra.",
            "Computo: Spark (batch/features), Samza (stream).",
            "Modelos: MLLib, XGBoost, TensorFlow.",
            "Ciclo: gestionar → entrenar → evaluar → desplegar → predecir → monitorear.",
            "Online (baja latencia) vs offline (entrenamiento / features historicas).",
            "",
            "AUTOEVALUACION: 3 sistemas open source + el flujo manage→monitor.",
        ],
        "fig": "fig_michelangelo.jpg",
        "notes": True,
    },
    {
        "title": "D. MapReduce vs Spark (preg. 3 del 2026-1)",
        "body": [
            "Limitaciones MapReduce: disco entre etapas; malo iterativo; latencia alta;",
            "poco interactivo; jobs rigidos Map→Reduce; encadenar jobs es caro.",
            "",
            "Spark: DAG en memoria; cache/persist; bueno para ML iterativo; shell interactivo;",
            "APIs SQL/ML/Streaming unificadas; linaje para fallos.",
            "",
            "Frase 20 s: MapReduce materializa en disco; Spark arma DAG lazy y ejecuta en memoria.",
            "AUTOEVALUACION: 3 limitaciones + 3 soluciones sin mirar.",
        ],
        "fig": "fig_mr_vs_spark.jpg",
        "notes": True,
    },
    {
        "title": "E. Streaming + interfaz Spark (preg. 4, 5 y 6)",
        "body": [
            "Integracion streaming: Kafka/socket/archivos → motor Spark → sinks",
            "(consola, Kafka, HDFS/Parquet). Checkpoint en HDFS.",
            "Structured Streaming = DataFrame/SQL sobre tabla infinita; tipico: micro-lotes.",
            "",
            "Como procesa Streaming: cortar flujo en lotes → mismas transformaciones que batch →",
            "ventanas (window) → sink → checkpoint/offsets. Driver coordina; executors ejecutan.",
            "",
            "Interfaz Spark (puntos clave): RDD/DataFrame/Dataset; transformaciones lazy vs acciones;",
            "Driver vs Executors; particiones; shuffle; cache; APIs unificadas; linaje.",
            "Frase: programas transformaciones; Spark arma DAG; una accion lo ejecuta.",
            "",
            "AUTOEVALUACION: dibuja fuente-motor-sink; lista 6 puntos de la interfaz.",
        ],
        "fig": "fig_spark_streaming.jpg",
        "notes": True,
    },
    {
        "title": "1. MapReduce (teoría crítica)",
        "body": [
            "Fuente: Dean & Ghemawat, OSDI 2004; Hadoop MapReduce Tutorial (Apache).",
            "",
            "MODELO: escribes Map y Reduce; el framework reparte, agrupa y tolera fallos.",
            "• Map (k1,v1) → lista(k2,v2): emite pares intermedios.",
            "• Shuffle/Sort: agrupa por clave y mueve datos por la red.",
            "• Reduce (k2, lista(v2)) → salida: combina todos los valores de esa clave.",
            "",
            "WordCount: map emite (palabra,1); reduce suma los 1 de cada palabra.",
            "",
            "Conceptos de examen: InputSplit, Combiner (mini-reduce local), Partitioner (hash%R),",
            "Shuffle, fault tolerance (re-ejecutar tasks).",
            "",
            "En Spark: map/flatMap/filter ≈ map; reduceByKey/join/aggregateByKey ≈ reduce+shuffle.",
            "Prefiere reduceByKey a groupByKey (combina localmente, menos red).",
            "",
            "AUTOEVALUACIÓN: define shuffle; explica combiner; escribe max-por-tipo como MapReduce.",
        ],
        "fig": "fig_mapreduce.jpg",
        "notes": True,
    },
    {
        "title": "2. HDFS + topología del clúster del final",
        "body": [
            "Fuente: Apache Hadoop — HDFS Architecture.",
            "",
            "NameNode = metadatos (árbol, permisos, mapa bloque→nodos). Los BYTES no pasan por él.",
            "DataNode = guarda bloques en disco; heartbeats + blockreports al NameNode.",
            "Archivo = secuencia de bloques replicados (factor configurable).",
            "",
            "En TU examen (máximo claridad):",
            "• Maestro: NameNode HDFS + Spark Master.",
            "• Esclavos: DataNode + Spark Worker (2 o más).",
            "Cliente pregunta metadatos al NameNode y lee/escribe directo con DataNodes.",
            "",
            "Frase oral 20 s: «El NameNode solo coordina metadatos; los datos viven replicados en DataNodes;",
            "Spark Master asigna tareas a Workers que idealmente leen datos locales.»",
            "",
            "AUTOEVALUACIÓN: dibuja de memoria maestro/esclavos con los 4 procesos.",
        ],
        "fig": "fig_cluster_hdfs_spark.jpg",
        "notes": True,
    },
    {
        "title": "3. Spark Core: RDD, lazy, shuffle",
        "body": [
            "Fuente: Spark RDD Programming Guide; Cluster Mode Overview.",
            "",
            "RDD: colección particionada, inmutable, tolerante a fallos por linaje (receta de cómputo).",
            "",
            "Transformaciones (lazy): map, filter, flatMap, reduceByKey, join, sortBy… NO ejecutan aún.",
            "Acciones: collect, count, reduce, saveAsTextFile… DISPARAN el cálculo.",
            "",
            "Narrow (sin shuffle): map, filter. Wide (shuffle): reduceByKey, groupByKey, join, sortByKey.",
            "cache()/persist() si reutilizas un RDD en varios jobs.",
            "",
            "Driver = tu programa; Executors/Workers ejecutan tasks sobre particiones.",
            "",
            "Truco defensa: «Nada corre hasta una acción; el plan es un DAG de stages separados por shuffles.»",
            "",
            "AUTOEVALUACIÓN: 3 transformaciones + 3 acciones; por qué lazy ayuda.",
        ],
        "fig": "fig_spark_lazy.jpg",
        "notes": True,
    },
    {
        "title": "4. Spark SQL, Parquet y Hive Metastore",
        "body": [
            "Fuente: Spark SQL Guide; Hive Tables in Spark; Parquet data source.",
            "",
            "DataFrame = tabla distribuida con esquema; Catalyst puede optimizar el plan.",
            "Operaciones típicas: filter, groupBy+agg, orderBy, join (inner/left/right/full),",
            "createOrReplaceTempView + spark.sql(...).",
            "",
            "Parquet: columnar + compresión; ideal en HDFS para ELT del final.",
            "df.write.parquet(\"hdfs://master:9000/salud/raw/\")",
            "",
            "Hive Metastore = catálogo (bases, tablas, esquemas, LOCATION de archivos).",
            "Sin metastore persistente, al cerrar la sesión pierdes el catálogo.",
            "enableHiveSupport() + CREATE DATABASE / CREATE TABLE … USING parquet LOCATION '...'",
            "",
            "Lógico vs físico: metadatos en Metastore; bytes en HDFS (Parquet).",
            "",
            "AUTOEVALUACIÓN: diferencia vista temporal vs tabla en metastore.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "5. ELT (lo que pide el enunciado) + scraping",
        "body": [
            "ETL = transformar antes de cargar. ELT = cargar primero y transformar en el motor.",
            "",
            "Flujo del final:",
            "1) Extract: scraping automatizado desde PNDA (descubrir resource + bajar por HTTP).",
            "2) Load: escribir Parquet en HDFS (evidencia obligatoria).",
            "3) Transform: Spark SQL / DataFrames sobre la BD lógica; de ahí salen features para ML.",
            "",
            "Informe debe incluir: diagrama scraping, diagrama ELT, evidencias Parquet HDFS,",
            "evidencias de BD lógica funcionando.",
            "",
            "Dataset: SALUD, no repetido, preferible reciente; citar URL, fecha, licencia, papers.",
            "Recomendado: dengue vigilancia 2000–2025 (tipo_dx C/P/S + edad + geo + tiempo).",
            "",
            "AUTOEVALUACIÓN: en una frase, por qué ELT y no ETL en un clúster.",
        ],
        "fig": "fig_elt.jpg",
        "notes": True,
    },
    {
        "title": "6. Machine Learning en Spark (MLP, SVM, RF, KNN)",
        "body": [
            "Fuente: Spark ML Classification and regression.",
            "",
            "Pipeline: limpieza → Indexer/Encoder → VectorAssembler(features) → split → fit → transform → Evaluator.",
            "",
            "• MultilayerPerceptronClassifier: red feedforward; capas entrada/ocultas/salida; softmax en salida.",
            "  Nota: spark.ml trae MLP de CLASIFICACIÓN. Si piden «regresión MLP», documenta target derivado",
            "  o usa un regresor (p.ej. RandomForestRegressor) para las métricas RMSE/MAE y explica la decisión.",
            "• LinearSVC: SVM lineal binario (Hinge Loss). Deriva label binario de un campo decimal si hace falta.",
            "• RandomForestClassifier / Regressor: ensemble robusto; ideal para una consulta de clasificación.",
            "• KNN: NO hay Estimator estándar en spark.ml. Debes entender el algoritmo (k vecinos, votación),",
            "  normalizar features, e implementarlo o justificar la estrategia. En teoría: sensible a escala y a k.",
            "",
            "Con dengue: clasificar tipo_dx; regresión sobre edad o conteos por semana-distrito.",
            "Siempre fija seed en el split train/test.",
            "",
            "AUTOEVALUACIÓN: ¿por qué escalar features para SVM/KNN/MLP?",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "7. Métricas de clasificación",
        "body": [
            "Fuente: Spark MLlib Evaluation Metrics.",
            "",
            "TP / TN / FP / FN construyen casi todas las métricas.",
            "Accuracy = (TP+TN)/N — engaña si hay desbalance.",
            "Precision = TP/(TP+FP) — de lo predicho positivo, ¿cuánto era cierto?",
            "Recall = TP/(TP+FN) — de los positivos reales, ¿cuántos hallé?",
            "F1 = 2PR/(P+R) — equilibrio precision–recall.",
            "",
            "En Spark: MulticlassClassificationEvaluator (f1, accuracy, …).",
            "Memoriza las 4 fórmulas y un ejemplo oral con dengue Confirmado vs no.",
        ],
        "fig": "fig_metricas_clf.jpg",
        "notes": True,
    },
    {
        "title": "8. Métricas de regresión y speedup",
        "body": [
            "MSE = media (y−ŷ)² · RMSE = √MSE (misma unidad que y).",
            "MAE = media |y−ŷ| · R² = 1 − SSres/SStot (puede ser negativo).",
            "RegressionEvaluator: rmse, mse, mae, r2.",
            "",
            "Speedup S(p) = T1 / Tp. Ideal ≈ p; real menor por shuffle, red, desbalance, overhead, dataset chico.",
            "Mide por modelo/job: tiempo, speedup, CPU y memoria promedio; explica la tabla (no solo pegas números).",
            "Evidencia: htop en nodos + Spark UI (stages, shuffle).",
            "",
            "Curvas de pérdida: si baja y se estabiliza → converge; si train↓ test↑ → overfitting.",
            "",
            "AUTOEVALUACIÓN: 3 razones de speedup sublineal.",
        ],
        "fig": "fig_regresion_speedup.jpg",
        "notes": True,
    },
    {
        "title": "9. Plan Parte 2 + entregables + errores típicos",
        "body": [
            "FASES: A Infra (manuales sem. 15, jps, UIs) → B Datos (scraping→Parquet→Metastore) →",
            "C ML (4 modelos, métricas, pérdida, clúster vs nodo) → D Informe/presentación con ítems del PDF.",
            "",
            "ENTREGABLES: .scala+salidas; informe; presentación; JSON SQL; scraping+Parquet;",
            "script ELT SQL; gráficos pérdida; dataset; demo en vivo.",
            "",
            "ERRORES TÍPICOS A EVITAR:",
            "1) Confundir NameNode con DataNode.",
            "2) Dec que una transformación «ya corrió» sin acción.",
            "3) Llamar ELT a un ETL (transformar antes de HDFS).",
            "4) Solo Accuracy en clases desbalanceadas.",
            "5) Comparar clúster vs nodo con códigos distintos.",
            "6) Dataset de salud repetido por otro grupo.",
            "7) Exposición >12 min / sin demo en vivo.",
            "8) Afirmar que Spark trae KNN listo en spark.ml sin matizar.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "10. Fórmulas exprés (memoriza esta página)",
        "body": [
            "Precision = TP/(TP+FP)     Recall = TP/(TP+FN)     F1 = 2PR/(P+R)",
            "Accuracy = (TP+TN)/N",
            "MSE = mean((y−ŷ)²)     RMSE = √MSE     MAE = mean(|y−ŷ|)",
            "R² = 1 − SSres/SStot",
            "Speedup = T1 / Tp",
            "",
            "MapReduce: Map → Shuffle → Reduce",
            "Spark: Transformaciones lazy → Acción dispara DAG",
            "ELT: Extract → Load(Parquet/HDFS) → Transform(SQL/Metastore) → ML",
            "",
            "Repite en voz alta 3 veces esta página. Luego cierra el PDF y escríbela de memoria en NOTAS.",
        ],
        "fig": None,
        "notes": True,
    },
    {
        "title": "11. Referencias (fuentes confiables)",
        "body": [
            "1. Dean & Ghemawat (2004). MapReduce. OSDI / Google Research.",
            "2. Apache Hadoop — HDFS Architecture.",
            "3. Apache Hadoop — MapReduce Tutorial.",
            "4. Apache Spark — RDD Programming Guide.",
            "5. Apache Spark — SQL, DataFrames and Datasets Guide.",
            "6. Apache Spark — Hive Tables.",
            "7. Apache Spark — Classification and regression (MLlib).",
            "8. Apache Spark — Evaluation Metrics.",
            "9. Apache Spark — Cluster Mode Overview.",
            "10. Manuales semana 15 del aula virtual (versiones oficiales del curso).",
            "11. PNDA — https://www.datosabiertos.gob.pe",
            "12. Enunciado: Finalcc531_262.pdf",
            "",
            "Espacio extra para anotar URLs de papers sobre tu dataset (dengue u otro):",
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
        self.cell(0, 6, "CC531 Final — Guía tablet  |  escribe en las zonas NOTAS", align="L")
        self.ln(8)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-12)
        self.set_font("ArialUni", "I", 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 8, f"pág. {self.page_no()}", align="C")


def add_note_box(pdf: StudyPDF, lines: int = 8, title: str = "NOTAS / dudas / dibujo"):
    pdf.ln(3)
    pdf.set_fill_color(248, 246, 242)
    pdf.set_draw_color(160, 140, 120)
    pdf.set_font("ArialUni", "B", 9)
    pdf.set_text_color(100, 70, 50)
    y0 = pdf.get_y()
    box_h = 6 + lines * 7
    # page break if needed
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
        if line.startswith("•") or line.startswith("1)") or line.startswith("2)") or line.startswith("3)") or line.startswith("4)") or line.startswith("5)") or line.startswith("6)") or line.startswith("7)") or line.startswith("8)"):
            pdf.set_font("ArialUni", "", 10)
            pdf.multi_cell(pdf.epw, 5, line)
        elif line.isupper() or line.startswith("PARTE") or line.startswith("Fuente:") or line.startswith("AUTOEVALUACIÓN") or line.startswith("CÓMO") or line.startswith("MODELO") or line.startswith("FASES") or line.startswith("ENTREGABLES") or line.startswith("ERRORES") or line.startswith("WordCount") or line.startswith("Pipeline") or line.startswith("Accuracy") or line.startswith("Precision") or line.startswith("Recall") or line.startswith("F1") or line.startswith("MSE") or line.startswith("Speedup") or line.startswith("MapReduce:") or line.startswith("Spark:") or line.startswith("ELT:"):
            # highlight key lines
            if line.startswith("AUTOEVALUACIÓN") or line.startswith("ERRORES") or line.startswith("CÓMO") or line.startswith("PARTE") or line.startswith("FASES") or line.startswith("ENTREGABLES"):
                pdf.set_font("ArialUni", "B", 10)
                pdf.set_text_color(122, 31, 43)
            elif line.startswith("Fuente:"):
                pdf.set_font("ArialUni", "I", 9)
                pdf.set_text_color(60, 60, 60)
            else:
                pdf.set_font("ArialUni", "", 10)
                pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(pdf.epw, 5, line)
            pdf.set_text_color(0, 0, 0)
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
    # width fit page
    max_w = pdf.epw
    pdf.image(str(path), w=max_w)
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
    pdf.set_fill_color(122, 31, 43)
    pdf.rect(0, 0, 210, 42, style="F")
    pdf.set_xy(pdf.l_margin, 12)
    pdf.set_font("ArialUni", "B", 18)
    pdf.set_text_color(255, 255, 255)
    pdf.multi_cell(pdf.epw, 8, "Guia de estudio - Examen Final", align="C")
    pdf.set_x(pdf.l_margin)
    pdf.set_font("ArialUni", "", 12)
    pdf.multi_cell(pdf.epw, 6, "CC531 A - Analisis en Macrodatos 2026-2", align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_xy(pdf.l_margin, 50)
    pdf.set_font("ArialUni", "", 11)
    pdf.multi_cell(
        pdf.epw,
        6,
        "Version TABLET: figuras + zonas NOTAS para lapiz/stylus.\n"
        "Revisada en 3 pases (cobertura del enunciado, claridad de estudio, huecos ML/ELT/dengue).\n"
        "No reemplaza los manuales de la semana 15 del aula virtual.",
    )
    pdf.ln(4)
    pdf.set_font("ArialUni", "B", 11)
    pdf.multi_cell(pdf.epw, 6, "Índice rápido")
    pdf.set_font("ArialUni", "", 10)
    for i, sec in enumerate(SECTIONS):
        pdf.multi_cell(pdf.epw, 5, f"{i}. {sec['title']}")

    add_note_box(pdf, lines=6, title="NOTAS — objetivos personales / fechas de entrega")

    for sec in SECTIONS:
        pdf.add_page()
        pdf.set_xy(pdf.l_margin, pdf.t_margin + 2)
        pdf.set_fill_color(122, 31, 43)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("ArialUni", "B", 12)
        pdf.cell(pdf.epw, 9, f"  {sec['title']}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(3)
        pdf.set_x(pdf.l_margin)
        put_paragraphs(pdf, sec["body"])
        if sec.get("fig"):
            pdf.set_x(pdf.l_margin)
            add_figure(pdf, sec["fig"], f"Figura de estudio - {sec['title']}")
        if sec.get("notes"):
            add_note_box(pdf, lines=10 if sec.get("extra_notes") else 7)
        if sec.get("extra_notes"):
            add_note_box(pdf, lines=10, title="NOTAS - papers / URLs de tu dataset")

    # Final blank notes page
    pdf.add_page()
    pdf.set_font("ArialUni", "B", 14)
    pdf.set_text_color(122, 31, 43)
    pdf.multi_cell(pdf.epw, 8, "Página libre de notas (simulacro Parte 1)")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("ArialUni", "", 10)
    pdf.multi_cell(
        pdf.epw,
        5,
        "Escribe aquí 6 respuestas cortas como en el lab: definición, dibujo y ejemplo.",
    )
    add_note_box(pdf, lines=18, title="HOJA DE SIMULACRO")

    pdf.output(str(OUT))
    print(f"OK {OUT}")
    print(f"pages={pdf.page_no()} bytes={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
