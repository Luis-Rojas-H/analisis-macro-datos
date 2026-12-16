# Prioridades — qué falta o está débil (Luis_2 = trabajo a presentar)

Orden: **P0** = riesgo alto en la oral / nota · **P1** = debería cerrarse antes de presentar · **P2** = mejora · **P3** = nice-to-have.

---

## P0 — Arreglar / verificar antes de la exposición

| # | Qué | Por qué importa | Acción concreta |
|---|---|---|---|
| 1 | **Consulta 3.5 (regresión continua) no corrió en Spark real** | El enunciado pide RMSE/MSE/MAE/R². Hoy las métricas son offline (sklearn), documentadas. Si el profesor exige “muéstralo en el clúster”, estás a medias. | Con tiempo: levantar 3 VMs y `spark-shell --master yarn -i ml/ML_Regresion_Continua_Estancia.scala`. Guardar log/JSON y, si cambia un decimal, alinear informe. |
| 2 | **Ensayo oral con números de Luis_2 (no los de Luis v1)** | Luis v1 no tenía baseline 60.8 %, recall clase-2=0, R²=0.149, speedup 0.48–0.72. Decir “≈61 %” genérico o “el modelo va bien” debilita. | Memorizar frases de `REPORTE_CUMPLIMIENTO_FINAL.md` § “Cómo explicar…”. |
| 3 | **Demo: VMs sanas + 69190 en `egresos_clean`** | Sin clúster vivo la demo cae al Plan B (solo PDF). | Checklist de `Guion_Demo_EnVivo.md` el día anterior. |
| 4 | **No sobrevender Accuracy de sexo ni decir que el clúster fue más rápido** | Contraevidencia en tus propias tablas. | RF: 62.67 % vs baseline **60.81 %**. Speedup **&lt; 1** siempre. |

---

## P1 — Cerrar huecos de entregable / coherencia

| # | Qué | Estado | Acción |
|---|---|---|---|
| 5 | **Guion demo sin paso 3.5** | **Actualizado** en esta sync (comandos + frase offline). | Releer minutos 6–11 del guion. |
| 6 | **Material de estudio / NotebookLM desfasado respecto a Luis_2** | Copiado desde Luis v1; hay que alinearlo a 3.5 + baseline + matrices. | Usar PDFs regenerados en `estudio_exposicion/` (esta sync). |
| 7 | **PDFs del informe/presentación vs `.tex`** | Deben corresponder a la última compilación de Luis_2. | Si editaste `.tex` después del PDF, recompilar LaTeX. |
| 8 | **JSON SQL del ELT** | Ya están en `resultados/sql/`. | Tener la ruta a mano si piden “entregable JSON SQL”. |

---

## P2 — Mejoras recomendadas (no bloquean si no hay tiempo)

| # | Qué | Impacto |
|---|---|---|
| 9 | Normalizar `departamento` (p.ej. variantes CALLAO) | Más limpio el GROUP BY; no cambia la validez de las métricas ya reportadas. |
| 10 | Captura/screenshot nueva de la corrida 3.5 en Spark (si la corres) | Evidencia visual simétrica a MLP/SVM/RF. |
| 11 | Incluir 3.5 en una slide dedicada si hoy solo está en conclusiones | Claridad en 12 min. |
| 12 | Tiempo de 3.5 en la tabla cluster vs nodo (si logras corrida real) | Completa el cuadro de speedup. |

---

## P3 — Opcional / estudio

| # | Qué |
|---|---|
| 13 | Audio/video NotebookLM con `Fuente_NotebookLM_ExamenFinal_INEN.pdf` + prompts actualizados |
| 14 | Simulacro 12 min con cronómetro (dos personas: uno presenta, otro pregunta) |

---

## Qué NO hay que “actualizar” desde Luis v1 hacia Luis_2

Luis_2 **ya supera** a Luis v1 en:

- Informe/presentación con baseline, matrices, speedup, regresión 3.5, referencias MINSA/INEI  
- `ml/ML_Regresion_Continua_Estancia.scala`, `scripts/offline_compute_all.py`  
- `resultados/ml_regresion_*.json`, `analisis_baseline_confusion.json`, `resultados/sql/*`  
- `REPORTE_CUMPLIMIENTO_FINAL.md`

**No sobrescribir** esos archivos con la carpeta Luis v1 (iría hacia atrás).

Lo que **sí** se trajo de Luis v1 en esta sync:

- Carpeta completa `estudio_exposicion/` (guías, PDFs, prompts NotebookLM, figuras)  
- Actualización del `Guion_Demo_EnVivo.md` (3.5 + lectura honesta)

---

## Resumen en una línea

**Prioridad #1:** correr 3.5 en Spark si puedes · **#2:** ensayar la oral con baseline/recall-0/speedup&lt;1 · **#3:** demo VMs · el resto es polish.
