import json
import math
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, confusion_matrix

BASE = r"C:\Users\User\Desktop\macro\Examen Final - MACRO\ExamenFinalMacro"
CSV = BASE + r"\dataset\Listado_pacientes_egresados_hospitalizacion_ene2022_nov2026.csv"
RES = BASE + r"\resultados"
SQLDIR = RES + r"\sql"

import os
os.makedirs(SQLDIR, exist_ok=True)

# ---------------------------------------------------------------
# 1. Reproducir egresos_raw -> egresos_clean (misma logica del ELT real en Spark SQL)
# ---------------------------------------------------------------
df_raw = pd.read_csv(CSV, encoding="latin-1", dtype=str)
filas_raw = len(df_raw)

df = df_raw[df_raw["FECHA_INGRESO"].notna() & df_raw["FECHA_EGRESO"].notna()].copy()

def parse_yyyymmdd(s):
    try:
        return pd.to_datetime(s, format="%Y%m%d", errors="coerce")
    except Exception:
        return pd.NaT

df["fecha_ingreso_dt"] = parse_yyyymmdd(df["FECHA_INGRESO"])
df["fecha_egreso_dt"] = parse_yyyymmdd(df["FECHA_EGRESO"])
df["estancia_dias"] = (df["fecha_egreso_dt"] - df["fecha_ingreso_dt"]).dt.days
df["departamento"] = df["LUGAR_RESIDENCIA"].fillna("").str.strip().str.split("-").str[0].str.strip()
df["edad"] = pd.to_numeric(df["EDAD"], errors="coerce")

filas_clean = len(df)

# ---------------------------------------------------------------
# 2. Agregados SQL reales (equivalentes a las consultas del ELT_saludfinal.sql), guardados como JSON
# ---------------------------------------------------------------
with open(SQLDIR + r"\conteo_raw_clean.json", "w", encoding="utf-8") as f:
    json.dump({"filas_raw": int(filas_raw), "filas_clean": int(filas_clean)}, f, ensure_ascii=False, indent=2)

grp = df.groupby("departamento").size().reset_index(name="n").sort_values("n", ascending=False)
grp.to_json(SQLDIR + r"\departamento_groupby.json", orient="records", force_ascii=False, indent=2)

stats = {
    "min_estancia_dias": float(df["estancia_dias"].min()),
    "max_estancia_dias": float(df["estancia_dias"].max()),
    "avg_estancia_dias": float(df["estancia_dias"].mean()),
}
with open(SQLDIR + r"\estancia_minmaxavg.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print("=== SQL agregados (reproducidos localmente sobre el mismo CSV, misma logica DATEDIFF del ELT) ===")
print("filas_raw:", filas_raw, "filas_clean:", filas_clean)
print(grp.head(8).to_string(index=False))
print(stats)

# ---------------------------------------------------------------
# 3. Preparar el mismo subconjunto de ML (filtros + top5/OTRO + muestra 30% seed=42)
# ---------------------------------------------------------------
ml_base = df[
    (df["estancia_dias"] >= 0) & (df["estancia_dias"] < 365) &
    df["SEXO"].notna() & df["departamento"].notna() & df["edad"].notna()
].copy()

dep_top5 = ["LIMA", "ANCASH", "PIURA", "CAJAMARCA", "ICA"]
ml_base["departamento_bucket"] = ml_base["departamento"].where(ml_base["departamento"].isin(dep_top5), "OTRO")

ml_sample = ml_base.sample(frac=0.3, random_state=42)
print("\nFilas base ML (filtradas):", len(ml_base), " | muestra 30% (pandas, seed=42):", len(ml_sample))

# ---------------------------------------------------------------
# 4. Regresion continua sobre estancia_dias (RMSE, MSE, MAE, R2) -- calculo real local (sklearn),
#    mismas features/filtros/muestra que MLP y SVM (edad, SEXO one-hot, departamento one-hot top5+OTRO).
#    Se ejecuta en Python porque Spark MLlib si tiene RandomForestRegressor pero el cluster de VMs
#    no estaba disponible en esta pasada; el .scala equivalente queda listo para correrlo en el cluster.
# ---------------------------------------------------------------
X = pd.get_dummies(ml_sample[["edad", "SEXO", "departamento_bucket"]], columns=["SEXO", "departamento_bucket"])
y = ml_sample["estancia_dias"].astype(float)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

reg = RandomForestRegressor(n_estimators=15, max_depth=5, random_state=42)
reg.fit(X_train, y_train)
y_pred = reg.predict(X_test)

mse = mean_squared_error(y_test, y_pred)
rmse = math.sqrt(mse)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n=== Regresion continua (estancia_dias), RandomForestRegressor local, n_test={len(y_test)} ===")
print(f"RMSE={rmse:.4f} MSE={mse:.4f} MAE={mae:.4f} R2={r2:.4f}")
print("media real estancia (test):", float(y_test.mean()), " desviacion std:", float(y_test.std()))

reg_metrics = {
    "modelo": "RandomForestRegressor (sklearn, local -- equivalente a RandomForestRegressor de Spark MLlib)",
    "features": list(X.columns),
    "n_train": int(len(y_train)),
    "n_test": int(len(y_test)),
    "rmse": rmse, "mse": mse, "mae": mae, "r2": r2,
    "media_real_test": float(y_test.mean()),
    "std_real_test": float(y_test.std()),
}
with open(RES + r"\ml_regresion_estancia.json", "w", encoding="utf-8") as f:
    json.dump(reg_metrics, f, ensure_ascii=False, indent=2)

pred_rows = pd.DataFrame({"estancia_real": y_test.values, "estancia_pred": y_pred}).reset_index(drop=True)
pred_rows.to_json(RES + r"\ml_regresion_estancia_predicciones.json", orient="records", force_ascii=False, indent=2)

# ---------------------------------------------------------------
# 5. Baseline de mayoria + matrices de confusion, calculadas desde los JSON REALES
#    ya generados por las corridas de Spark en el cluster (label/prediction reales).
# ---------------------------------------------------------------
def leer_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return pd.DataFrame(rows)

resultado_resumen = {}

for nombre, archivo, clases in [
    ("mlp_estancia", "ml_mlp_estancia.json", [0, 1, 2]),
    ("svm_estancia", "ml_svm_estancia.json", [0, 1, 2]),
    ("randomforest_sexo", "ml_randomforest_sexo.json", [0, 1]),
    ("knn_sexo", "ml_knn_sexo.json", [0, 1]),
]:
    d = leer_jsonl(RES + "\\" + archivo)
    n = len(d)
    labels = d["label"].astype(int)
    preds = d["prediction"].astype(int)

    dist = labels.value_counts().sort_index()
    clase_mayoritaria = int(dist.idxmax())
    baseline_acc = float(dist.max() / n)
    modelo_acc = float((labels == preds).mean())

    cm = confusion_matrix(labels, preds, labels=clases)

    # recall por clase (soporte real vs prediccion real del label)
    recall_por_clase = {}
    soporte_por_clase = {}
    for c in clases:
        soporte = int((labels == c).sum())
        acertados = int(((labels == c) & (preds == c)).sum())
        soporte_por_clase[c] = soporte
        recall_por_clase[c] = (acertados / soporte) if soporte > 0 else None

    pred_dist = preds.value_counts().sort_index().to_dict()

    resultado_resumen[nombre] = {
        "n_test": int(n),
        "distribucion_label_real": {int(k): int(v) for k, v in dist.to_dict().items()},
        "distribucion_predicciones": {int(k): int(v) for k, v in pred_dist.items()},
        "clase_mayoritaria": clase_mayoritaria,
        "baseline_accuracy_mayoria": baseline_acc,
        "modelo_accuracy": modelo_acc,
        "matriz_confusion_orden_clases": clases,
        "matriz_confusion": cm.tolist(),
        "recall_por_clase": recall_por_clase,
        "soporte_por_clase": soporte_por_clase,
    }

    print(f"\n=== {nombre} (n_test={n}) ===")
    print("distribucion label real:", dist.to_dict())
    print("distribucion predicciones:", pred_dist)
    print(f"baseline (predecir siempre clase {clase_mayoritaria}): {baseline_acc:.4f}")
    print(f"accuracy real del modelo: {modelo_acc:.4f}")
    print("matriz de confusion (filas=real, cols=prediccion), clases", clases, ":\n", cm)
    print("recall por clase:", recall_por_clase)

with open(RES + r"\analisis_baseline_confusion.json", "w", encoding="utf-8") as f:
    json.dump(resultado_resumen, f, ensure_ascii=False, indent=2)

print("\nOFFLINE_COMPUTE_OK")
