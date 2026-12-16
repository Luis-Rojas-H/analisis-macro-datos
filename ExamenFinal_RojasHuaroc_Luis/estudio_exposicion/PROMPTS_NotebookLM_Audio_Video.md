# Prompts para NotebookLM (u otro generador)

**Fuente a subir:** `Fuente_NotebookLM_ExamenFinal_INEN.pdf`

Copia cada prompt tal cual en el chat / personalización del Audio Overview o del Video.

---

## Prompt AUDIO (estudio / repaso oral)

```
Genera un Audio Overview de ESTUDIO en español, tono universitario claro (no infantil ni de marketing), como si dos tutores me prepararan para la exposición oral del Examen Final de Macrodatos.

Usa SOLO la fuente PDF subida. No inventes métricas, tiempos, IPs, versiones ni conclusiones.

Estructura obligatoria del audio (~15–25 min si es posible; si el sistema limita duración, prioriza lo marcado con ★):

1) Apertura (1 min): qué es el proyecto (egresos hospitalarios del INEN), quiénes lo hicieron, qué debe demostrar el examen.
2) ★ Glosario hablado: la PRIMERA vez que digas cada sigla, expándela completa (HDFS, YARN, PNDA, CKAN, ELT, ETL, MLP, SVM, RF, KNN, Hive Metastore, Parquet, etc.) y di su rol en ESTE proyecto.
3) ★ Arquitectura del clúster: master .10 / workers .11 .12, demonios, Spark sobre YARN, problema de tmpfs/Disk quota exceeded y la solución.
4) Dataset INEN: 69 190 filas, ejemplo de la paciente de 95 años → estancia 7 días, departamento LIMA; notas de calidad de datos.
5) Scraping + ELT: CKAN + fallback, Parquet en HDFS, egresos_raw → egresos_clean. Diferencia ELT vs ETL.
6) ★ Las 4 consultas ML con números EXACTOS:
   - MLP 0.3948 / SVM 0.3872 (estancia ≈ azar; falta señal clínica)
   - RF 0.6267 / KNN 0.6000 (sexo)
   - SIEMPRE comparar sexo contra línea base ~61 % FEMENINO (lift ~2 puntos, modesto)
7) ★ Comparación clúster vs nodo único: tiempos de la tabla; speedup < 1; por qué el nodo ganó (overhead YARN + dato chico + VMs 1.6 GB).
8) Mini bloque teoría: MapReduce / lazy Spark / NameNode vs DataNode (corto).
9) Simulacro oral: guion de 12 minutos + 4–5 preguntas difíciles con respuestas modelo.
10) Cierre: mensaje único de 5 bullets memorizables + “repíte las 4 accuracies en voz alta”.

Estilo: didáctico, pausado en números, enfatizar DOMINIO (honestidad sobre métricas y speedup).
Uno de los tutores puede hacer de “profesor escéptico” y el otro responder con las frases de defensa del PDF.
No uses inglés salvo nombres propios de tecnologías. No digas que el modelo es “excelente” ni que “el clúster siempre es más rápido”.
```

---

## Prompt VIDEO (estudio visual / ensayo de exposición)

```
Genera un VIDEO de estudio en español, estilo pizarra / explicación visual clara, para prepararme para la exposición del Examen Final (máximo útil ~8–12 minutos de narración, o el máximo que permita la herramienta).

Usa SOLO la fuente PDF. No inventes datos. Cada vez que aparezca una sigla por primera vez en pantalla o narración, muéstrala EXPANDIDA (ej. “YARN = Yet Another Resource Negotiator”).

Guion visual por escenas:

ESCENA 1 — Portada (10 s): “Egresos hospitalarios INEN · CC531 Examen Final · Spark + HDFS + ELT + ML”.

ESCENA 2 — Mapa del pipeline (45–60 s): diagrama animado o secuencial:
PNDA/CKAN → Scraping → HDFS (CSV+Parquet) → Hive Metastore / Spark SQL (saludfinal) → egresos_raw → egresos_clean → 4 modelos ML.
Narrar cada flecha en una frase.

ESCENA 3 — Clúster (60–90 s): tres cajas master / worker1 / worker2 con IPs y demonios.
Destacar el problema tmpfs → Disk quota exceeded y la solución yarn.nodemanager.local-dirs.

ESCENA 4 — Dataset + ejemplo (45 s): 69 190 filas; tarjeta visual del ejemplo FEMENINO / 95 años / estancia 7 / LIMA.

ESCENA 5 — Scraping + ELT (60 s): 4 pasos del scraping; contraste ETL vs ELT; raw → clean.

ESCENA 6 — Resultados ML (90 s): tabla grande con las 4 accuracies/F1.
Barras o texto: estancia vs azar 33 %; sexo RF vs baseline 61 %.
Texto en pantalla: “Lift modesto · no sobrevender Accuracy”.

ESCENA 7 — Clúster vs nodo (60 s): tabla de tiempos; fórmula Speedup = T_nodo / T_clúster < 1;
explicar overhead YARN en VMs de 1.6 GB.

ESCENA 8 — Guion 12 min (45 s): timeline minuto a minuto (qué mostrar en vivo).

ESCENA 9 — Cierre (30 s): 5 bullets del mensaje único + accuracies 0.3948 · 0.3872 · 0.6267 · 0.6000.

Estilo visual: alto contraste, poco texto por pantalla, números grandes, español correcto.
Narración calmada, como ensayo de exposición ante el profesor.
Prohibido: afirmar que el clúster fue más rápido; inventar papers; omitir la línea base del sexo.
```

---

## Cómo usarlo en NotebookLM (pasos rápidos)

1. Crear un notebook nuevo.
2. Subir **solo** (o primero) `Fuente_NotebookLM_ExamenFinal_INEN.pdf`.
3. Opcional: subir también `Guia_Estudio_Exposicion_ExamenFinal.md` / PDF de estudio si quieres más detalle.
4. Pegar el **Prompt AUDIO** en la personalización del Audio Overview / chat pidiendo el overview.
5. Pegar el **Prompt VIDEO** al generar el Video Overview (o la función de video que ofrezca tu cuenta).
6. Si el audio se corta: pide “continúa desde la sección de Machine Learning” citando el PDF.
