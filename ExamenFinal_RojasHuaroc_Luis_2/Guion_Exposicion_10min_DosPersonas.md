# Guion de exposición — 10 minutos (dos personas)

**Presentación:** `presentacion/Presentacion_Final.pdf`  
**Quién inicia:** Luis Antonio Rojas Huaroc  
**Quién cierra:** Breiner Catalino Morales  

**Regla de oro:** hablar como en clase, con las slides abiertas. No leer en voz de robot. Si se atrasa el tiempo, saltar la slide de “métricas idénticas” y pasar directo a conclusiones.

---

## Reparto (quién lleva qué)

| Minutos | Slides (aprox.) | Quién | Tema |
|:---:|---|---|---|
| 0:00 – 5:00 | Portada → Metastore | **Luis** | Contexto, dataset, clúster, problema real, Hive |
| 5:00 – 10:00 | Scraping → Conclusiones | **Breiner** | Scraping, ELT, ML, comparación, cierre |

**Pase de testigo (≈ minuto 5):** Luis termina Metastore y dice:  
*«Con eso ya teníamos base lógica. Breiner va a mostrar cómo entró el dato y qué salió del ML.»*  
Breiner toma el control del teclado/pointer.

---

## Antes de empezar (10 segundos, Luis)

Luis: «Buenas. Somos Luis Rojas y Breiner Morales. Vamos a presentar el examen final: egresos hospitalarios del INEN sobre un clúster Spark con HDFS, scraping, ELT y cuatro consultas de machine learning. Son unos diez minutos.»

*(Avanzar a la slide «Qué pide este examen».)*

---

# PARTE 1 — LUIS (0:00 – 5:00)

### Slide: Qué pide este examen (~45 s)

Luis:  
«El enunciado pide cinco piezas encadenadas. Primero, un clúster Spark sobre HDFS: un maestro y dos trabajadores. Segundo, un Hive Metastore para manejar bases de datos lógicas, no solo archivos sueltos. Tercero, web scraping automático desde la Plataforma Nacional de Datos Abiertos, sin bajar el CSV a mano. Cuarto, un ELT: cargar el crudo y transformarlo dentro de Spark SQL. Y quinto, cuatro consultas de machine learning, corridas en el clúster y también en un solo nodo, para comparar.»

*(Siguiente slide.)*

### Slide: Dataset INEN (~50 s)

Luis:  
«Trabajamos con el listado de egresos del Instituto Nacional de Enfermedades Neoplásicas: pacientes dados de alta. Está en la categoría Salud de datos abiertos. Son sesenta y nueve mil ciento noventa registros, de enero del veintidós a noviembre del veintiséis. Es de los más recientes de esa categoría.

Una fila típica se ve así: sexo femenino, noventa y cinco años, ingresó el cinco de enero y egresó el doce. De ahí sacamos dos campos que usamos todo el rato: estancia en días —en este caso siete— y departamento, que es el primer tramo del lugar de residencia: Lima.»

*(Siguiente.)*

### Slide: Arquitectura del clúster (~50 s)

Luis:  
«Reutilizamos el clúster del parcial. Tres máquinas virtuales en red solo-anfitrión. El master, en punto diez, lleva el NameNode de HDFS y el ResourceManager de YARN; desde ahí lanzamos Spark. Los workers, once y doce, tienen DataNode, NodeManager y los ejecutores. Spark tres punto cinco ocho sobre Hadoop tres punto tres seis. Cada VM tiene apenas uno punto seis gigas de RAM; eso condicionó casi todo lo que viene después.»

*(Siguiente.)*

### Slide: Problema real / Disk quota (~50 s)

Luis:  
«Un detalle que conviene contar: al principio los jobs fallaban con “Disk quota exceeded”. Resulta que el caché local de YARN apuntaba a `/tmp`, y en estas VMs `/tmp` es tmpfs: vive en RAM, no en disco, con unos ochocientos megas. Al descomprimir los jars de Spark se llenaba y se caía. Lo resolvimos redirigiendo `yarn.nodemanager.local-dirs` a disco real. Sin eso, el clúster no servía.»

*(Siguiente.)*

### Slide: Hive Metastore (~55 s) — **Luis cierra su bloque**

Luis:  
«Para las bases lógicas usamos Hive Metastore. Spark ya trae las clases de Hive; no instalamos un servicio aparte. Optamos por Derby embebido, más liviano para dos personas trabajando por turnos. Creamos la base `saludfinal` y se ve en `SHOW DATABASES`. Importante: el catálogo —los nombres de tablas— está en Derby en el driver; los datos de cada tabla sí viven en HDFS, así que el clúster los puede leer.

Con eso ya teníamos la base lógica lista. Breiner va a mostrar cómo entró el dato desde la PNDA y qué salió en el machine learning.»

*(Pasa el control a Breiner. Siguiente slide: Web Scraping.)*

---

# PARTE 2 — BREINER (5:00 – 10:00)

### Slide: Web Scraping (~55 s)

Breiner:  
«El scraping hace cinco pasos. Pregunta a la API de la PNDA dónde está el CSV, lo descarga por HTTP, lo guarda en HDFS, lo lee como DataFrame y lo escribe en Parquet. Si la API de CKAN no responde —nos pasó—, el programa usa una URL de respaldo y sigue solo. En la corrida real bajamos ocho millones novecientos cuarenta y cuatro mil bytes y leímos exactamente sesenta y nueve mil ciento noventa filas, igual que el archivo oficial del INEN.»

*(Siguiente.)*

### Slide: ELT (~55 s)

Breiner:  
«El flujo es ELT, no ETL. Primero cargamos el crudo tal cual en `egresos_raw`; después, dentro de Spark SQL, transformamos a `egresos_clean`. En la misma fila del ejemplo aparecen estancia siete días y departamento Lima. Sobre las sesenta y nueve mil filas: mínimo cero, máximo setecientos treinta y uno, promedio siete punto ochenta y ocho días. Lima concentra unos treinta y nueve mil egresos, más de la mitad.»

*(Siguiente.)*

### Slide: Por qué discretizamos (~40 s)

Breiner:  
«El enunciado pide MLP y SVM sobre un campo decimal, en lógica de regresión. Spark MLlib no trae MLP ni SVM de regresión, solo clasificación. Entonces discretizamos `estancia_dias` en tres cuantiles: bajo, medio y alto. La fila de siete días cae en alto. Eso está permitido: el enunciado dice que si no hay el algoritmo, se puede derivar.»

*(Siguiente.)*

### Slide: Consultas 3.1 y 3.2 — estancia (~70 s)

Breiner:  
«Pregunta: ¿edad, sexo y departamento predicen el rango de estancia? Con Multilayer Perceptron llegamos a accuracy cero punto treinta y nueve; con SVM, similar. La línea base de mayoría anda por treinta y seis por ciento. O sea, apenas por encima del azar. Además, el MLP **nunca** predice la clase de estancias más largas: recall cero en esa clase. Tiene sentido: cuánto dura una hospitalización depende del cuadro clínico, y ese dato no está en el dataset.»

*(Siguiente.)*

### Slide: Consultas 3.3 y 3.4 — sexo (~65 s)

Breiner:  
«Con edad, estancia y departamento intentamos predecir el sexo. Random Forest, nativo de Spark, da cero punto sesenta y tres. KNN lo implementamos nosotros —MLlib no lo trae— con k igual a cinco; da cero punto sesenta, pero con solo sesenta filas de prueba, así que no se compara uno a uno con el Forest.

La lectura honesta: si uno predijera siempre femenino, ya acertaría cerca del sesenta punto ocho por ciento. El Forest gana menos de dos puntos. Acierta mucho en femenino y apenas un catorce por ciento en masculino: tiende a la clase mayoritaria.»

*(Siguiente.)*

### Slide: Clúster vs nodo — tiempos (~55 s)

Breiner:  
«Medimos scraping, ELT y las dos corridas de ML en clúster y en un solo nodo. En los cuatro casos ganó el nodo único. El speedup, tiempo del nodo sobre tiempo del clúster, quedó entre cero punto cuarenta y ocho y cero punto setenta y dos: menor que uno. No es un error. El dataset es chico frente al costo de armar contenedores YARN, JVMs y red entre tres VMs de uno punto seis gigas. Con datos realmente grandes, eso se invertiría.»

*(Si van justos de tiempo: saltar la slide «métricas no cambian» y pasar a Conclusiones.)*

### Slide: Métricas idénticas (~25 s) — opcional si hay margen

Breiner:  
«Las métricas de clasificación salen iguales en clúster y en nodo único porque usamos la misma muestra al treinta por ciento y la misma semilla. Cambia el tiempo, no el aprendizaje.»

*(Siguiente.)*

### Slide: Conclusiones (~50 s) — **Breiner cierra**

Breiner:  
«Para cerrar. Uno: el clúster quedó operativo de verdad, incluso después de corregir el problema del tmpfs. Dos: scraping y ELT cuadran con el archivo oficial: sesenta y nueve mil ciento noventa filas. Tres: los modelos se midieron bien, pero casi no superan la línea base; aprendimos a implementar y a leer resultados, no a armar un predictor clínico. Cuatro: una regresión continua extra sobre estancia da R cuadrado cero punto quince, la misma lectura. Cinco: a esta escala, el nodo único ganó siempre; distribuir no siempre es más rápido.

Gracias. Quedamos atentos a preguntas.»

*(Luis puede sumarse con un «gracias» breve si hace falta, pero Breiner es quien cierra.)*

---

## Timing de control (ensayo con cronómetro)

| Marca | Debe estar en… |
|:---:|---|
| 1:30 | Dataset terminado |
| 3:00 | Problema tmpfs |
| 5:00 | **Pase Luis → Breiner** (fin Metastore) |
| 6:30 | ELT terminado |
| 8:00 | ML sexo terminado |
| 9:20 | Comparación tiempos |
| 10:00 | Fin conclusiones |

Si a los **4:30** Luis aún no llegó a Metastore: acortar el problema tmpfs a dos frases.  
Si a los **8:30** Breiner aún está en estancia: pasar sexo en 40 s y saltar “métricas idénticas”.

---

## Frases cortas si preguntan (cualquiera de los dos)

- **¿Falló el scraping?** «No: si cae la API, usa la URL de respaldo; los bytes coinciden con el oficial.»  
- **¿Por qué no regresión en MLP/SVM?** «MLlib no trae esos regressors; discretizamos, y además reportamos una regresión continua aparte con RMSE y R cuadrado.»  
- **¿62 % es bueno?** «Contra sesenta punto ocho de mayoría, el lift es chico; lo decimos así.»  
- **¿Por qué el clúster más lento?** «Overhead de YARN con un dataset de unos nueve megas en VMs chicas.»

---

## Notas de estilo (para que no suene leído)

1. Mirar a la clase al decir los números clave; la slide ya los muestra.  
2. Un solo “pase” claro a mitad; no interrumpirse.  
3. Si hay demo en vivo aparte, este guion es **solo** la presentación de slides (10 min). La demo se hace antes o después según indiquen.
