"""FastAPI web server for interactive ICS cyberattack detection on HAI-21.03."""

from __future__ import annotations

import hashlib
import io
import json
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

from src.config import ALL_LABEL_COLS, BASE_DIR, FIGURES_DIR, METRICS_DIR, MODELS_DIR, RAW_DATA_DIR, TARGET_COL, TIME_COL
from src.feature_engineering import add_temporal_features
from src.preprocessing import clean_sensor_frame

WEB_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEB_DIR / "static"

MODEL_FILES = {
    "Random Forest": MODELS_DIR / "optimized_random_forest.joblib",
    "Decision Tree": MODELS_DIR / "optimized_decision_tree.joblib",
    "SVM": MODELS_DIR / "optimized_svm.joblib",
    "KNN": MODELS_DIR / "optimized_knn.joblib",
}

KEY_SENSORS = [
    ("P1_LIT01", "Mức nước nồi hơi P1 (LIT01)"),
    ("P1_FT01", "Lưu lượng cấp P1 (FT01)"),
    ("P1_PIT01", "Áp suất hơi P1 (PIT01)"),
    ("P1_LCV01D", "Van điều tiết mức P1 (LCV01D)"),
    ("P1_PCV01D", "Van điều tiết áp suất P1 (PCV01D)"),
    ("P2_CO_rpm", "Tốc độ trục quay Tua-bin P2 (rpm)"),
]

app = FastAPI(title="ICS Cyberattack Detection - HAI-21.03", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_CACHE: dict[str, Any] = {}


def get_pipeline_meta() -> dict[str, Any]:
    if "meta" not in _CACHE:
        meta_path = MODELS_DIR / "best_pipeline_meta.joblib"
        if not meta_path.exists():
            raise HTTPException(status_code=500, detail="Missing models/best_pipeline_meta.joblib")
        _CACHE["meta"] = joblib.load(meta_path)
    return _CACHE["meta"]


def get_model(model_name: str) -> Any:
    if model_name not in MODEL_FILES:
        raise HTTPException(status_code=400, detail=f"Unsupported model: {model_name}")
    cache_key = f"model::{model_name}"
    if cache_key not in _CACHE:
        path = MODEL_FILES[model_name]
        if not path.exists():
            raise HTTPException(status_code=500, detail=f"Model file missing: {path.name}")
        _CACHE[cache_key] = joblib.load(path)
    return _CACHE[cache_key]


def extract_intervals(labels: np.ndarray, times: list[str]) -> list[dict[str, Any]]:
    intervals: list[dict[str, Any]] = []
    in_ep = False
    start = 0
    for idx, val in enumerate(labels):
        if val == 1 and not in_ep:
            in_ep = True
            start = idx
        elif val == 0 and in_ep:
            in_ep = False
            intervals.append(
                {
                    "id": len(intervals) + 1,
                    "start_idx": start,
                    "end_idx": idx - 1,
                    "start_time": times[start],
                    "end_time": times[idx - 1],
                    "duration_sec": idx - start,
                }
            )
    if in_ep:
        intervals.append(
            {
                "id": len(intervals) + 1,
                "start_idx": start,
                "end_idx": len(labels) - 1,
                "start_time": times[start],
                "end_time": times[-1],
                "duration_sec": len(labels) - start,
            }
        )
    return intervals


def run_inference_on_df(
    df: pd.DataFrame,
    source_name: str,
    model_name: str,
    max_chart_points: int = 1200,
    file_sha256: str | None = None,
) -> dict[str, Any]:
    meta = get_pipeline_meta()
    model = get_model(model_name)

    work_df = df.copy()
    work_df["source_file"] = source_name

    t_fe0 = time.perf_counter()
    df_fe, _ = add_temporal_features(
        work_df,
        meta["base_sensor_cols"],
        rolling_window=meta["rolling_window"],
        baseline_window=meta.get("baseline_window", 30),
    )
    active_cols = meta["all_engineered_cols"]
    for col in active_cols:
        if col not in df_fe.columns:
            raise HTTPException(status_code=400, detail=f"Uploaded CSV missing required sensor column: {col}")

    df_clean, _ = clean_sensor_frame(df_fe, active_cols)
    X_scaled = meta["scaler"].transform(df_clean[active_cols].to_numpy(dtype=np.float32))
    X_sel = X_scaled[:, meta["selected_indices"]]
    fe_time_ms = (time.perf_counter() - t_fe0) * 1000.0

    t_pred0 = time.perf_counter()
    preds = model.predict(X_sel).astype(int)
    probs = model.predict_proba(X_sel)[:, 1] if hasattr(model, "predict_proba") else None
    pred_time_ms = (time.perf_counter() - t_pred0) * 1000.0

    if file_sha256 is None:
        raw_bytes = pd.util.hash_pandas_object(df.head(500), index=False).to_numpy().tobytes()
        file_sha256 = hashlib.sha256(raw_bytes).hexdigest()[:16]

    n_total = len(preds)
    n_attack = int((preds == 1).sum())
    n_normal = n_total - n_attack
    times = df[TIME_COL].astype(str).tolist() if TIME_COL in df.columns else [str(i) for i in range(n_total)]

    has_ground_truth = TARGET_COL in df.columns
    eval_metrics = None
    actual = None
    actual_intervals: list[dict[str, Any]] = []

    if has_ground_truth:
        actual = df[TARGET_COL].to_numpy(dtype=int)
        cm = confusion_matrix(actual, preds, labels=[0, 1])
        tn, fp, fn, tp = [int(v) for v in cm.ravel()]
        fpr_pct = round(100.0 * fp / max(fp + tn, 1), 4)
        eval_metrics = {
            "accuracy": round(float(accuracy_score(actual, preds)), 4),
            "precision": round(float(precision_score(actual, preds, zero_division=0)), 4),
            "recall": round(float(recall_score(actual, preds, zero_division=0)), 4),
            "f1_score": round(float(f1_score(actual, preds, zero_division=0)), 4),
            "tn": tn,
            "fp": fp,
            "fn": fn,
            "tp": tp,
            "fpr_pct": fpr_pct,
            "actual_attacks": int((actual == 1).sum()),
        }
        actual_intervals = extract_intervals(actual, times)

    pred_intervals = extract_intervals(preds, times)

    # Downsample chart telemetry by chunked max-label aggregation so no attack spike is ever lost
    step = max(1, n_total // max_chart_points)
    chart_indices = []
    chart_pred = []
    chart_actual = []
    for start in range(0, n_total, step):
        end = min(n_total, start + step)
        # Prefer showing an attack point inside the bucket if present
        bucket_pred = preds[start:end]
        if (bucket_pred == 1).any():
            pick = start + int(np.argmax(bucket_pred))
        elif actual is not None and (actual[start:end] == 1).any():
            pick = start + int(np.argmax(actual[start:end]))
        else:
            pick = start
        chart_indices.append(pick)
        chart_pred.append(int(bucket_pred.max()))
        if actual is not None:
            chart_actual.append(int(actual[start:end].max()))

    sensors_payload = []
    for col, label in KEY_SENSORS:
        if col in df.columns:
            vals = df[col].iloc[chart_indices].round(3).tolist()
            sensors_payload.append({"id": col, "label": label, "values": vals})

    # Recent / alert rows sample (up to 60 rows around detected attacks for table preview)
    attack_idx = np.where(preds == 1)[0]
    sample_idx = attack_idx[:40] if len(attack_idx) > 0 else np.arange(min(25, n_total))
    preview_rows = []
    for i in sample_idx:
        row_obj = {
            "row": int(i),
            "time": times[int(i)],
            "predicted": "Attack" if preds[int(i)] == 1 else "Normal",
            "attack_prob_pct": round(float(probs[int(i)] * 100.0), 1) if probs is not None else None,
            "P1_LIT01": round(float(df["P1_LIT01"].iloc[int(i)]), 2) if "P1_LIT01" in df.columns else None,
            "P1_FT01": round(float(df["P1_FT01"].iloc[int(i)]), 2) if "P1_FT01" in df.columns else None,
            "P1_PIT01": round(float(df["P1_PIT01"].iloc[int(i)]), 3) if "P1_PIT01" in df.columns else None,
            "P1_LCV01D": round(float(df["P1_LCV01D"].iloc[int(i)]), 2) if "P1_LCV01D" in df.columns else None,
        }
        if actual is not None:
            row_obj["actual"] = "Attack" if actual[int(i)] == 1 else "Normal"
        preview_rows.append(row_obj)

    export_df = pd.DataFrame(
        {
            "row_index": np.arange(n_total),
            "time": times,
            "predicted_label": preds,
            "predicted_status": np.where(preds == 1, "Attack", "Normal"),
        }
    )
    if probs is not None:
        export_df["attack_probability"] = np.round(probs, 4)
    if actual is not None:
        export_df["actual_label"] = actual
    _CACHE["last_export_csv"] = export_df.to_csv(index=False)
    _CACHE["last_export_name"] = f"predictions_{Path(source_name).stem}.csv"

    return {
        "source_name": source_name,
        "model_name": model_name,
        "audit": {
            "sha256_prefix": file_sha256,
            "matrix_shape": [int(X_sel.shape[0]), int(X_sel.shape[1])],
            "model_file": MODEL_FILES[model_name].name,
            "labels_stripped": True,
        },
        "total_samples": n_total,
        "predicted_normal": n_normal,
        "predicted_attacks": n_attack,
        "attack_rate_pct": round(100.0 * n_attack / max(n_total, 1), 3),
        "feature_time_ms": round(fe_time_ms, 1),
        "predict_time_ms": round(pred_time_ms, 1),
        "has_ground_truth": has_ground_truth,
        "metrics": eval_metrics,
        "predicted_episodes_count": len(pred_intervals),
        "actual_episodes_count": len(actual_intervals),
        "actual_episodes": actual_intervals[:30],
        "predicted_episodes": pred_intervals[:30],
        "chart": {
            "times": [times[i] for i in chart_indices],
            "indices": chart_indices,
            "predicted": chart_pred,
            "actual": chart_actual if has_ground_truth else None,
            "sensors": sensors_payload,
        },
        "preview_rows": preview_rows,
    }


@app.get("/", response_class=HTMLResponse)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/overview")
def api_overview() -> dict[str, Any]:
    eda = json.loads((METRICS_DIR / "eda_summary.json").read_text(encoding="utf-8"))
    baseline = json.loads((METRICS_DIR / "baseline_metrics.json").read_text(encoding="utf-8"))
    optimized = json.loads((METRICS_DIR / "optimized_metrics.json").read_text(encoding="utf-8"))
    episodes = pd.read_csv(METRICS_DIR / "episode_detection_test4_test5.csv").to_dict(orient="records")
    figures = sorted([p.name for p in FIGURES_DIR.glob("*.png")]) if FIGURES_DIR.exists() else []
    datasets = sorted([p.name for p in RAW_DATA_DIR.glob("*.csv.gz")]) if RAW_DATA_DIR.exists() else []
    return {
        "project": {
            "title": "Phát hiện tấn công mạng trong hệ thống công nghiệp dựa trên học máy và phân tích dữ liệu cảm biến",
            "student": "Trần Nhật Minh (1771020478 – CNTT 17-02)",
            "advisor": "Th.s Vũ Hải Canh",
            "dataset": "HAI-21.03 (Boiler P1, Turbine P2, Water Treatment P3, HIL P4)",
        },
        "eda": eda,
        "baseline": baseline,
        "optimized": optimized,
        "episodes_test4_test5": episodes,
        "figures": figures,
        "datasets": datasets,
        "models": list(MODEL_FILES.keys()),
    }


@app.post("/api/analyze-preset")
def api_analyze_preset(filename: str = Form("test4.csv.gz"), model_name: str = Form("Random Forest")) -> dict[str, Any]:
    path = RAW_DATA_DIR / Path(filename).name
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Dataset not found: {filename}")
    raw_bytes = path.read_bytes()
    file_hash = hashlib.sha256(raw_bytes).hexdigest()[:16]
    df = pd.read_csv(io.BytesIO(raw_bytes), compression="gzip" if path.name.endswith(".gz") else None)
    return run_inference_on_df(df, path.name, model_name, file_sha256=file_hash)


@app.post("/api/analyze-upload")
async def api_analyze_upload(file: UploadFile = File(...), model_name: str = Form("Random Forest")) -> dict[str, Any]:
    content = await file.read()
    fname = file.filename or "uploaded.csv"
    file_hash = hashlib.sha256(content).hexdigest()[:16]
    try:
        if fname.endswith(".gz"):
            df = pd.read_csv(io.BytesIO(content), compression="gzip")
        else:
            df = pd.read_csv(io.BytesIO(content))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid CSV file: {exc}") from exc
    return run_inference_on_df(df, fname, model_name, file_sha256=file_hash)


@app.get("/api/sample-clean-csv")
def api_sample_clean_csv() -> Response:
    path = RAW_DATA_DIR / "train1.csv.gz"
    if not path.exists():
        raise HTTPException(status_code=404, detail="train1.csv.gz not found")
    df = pd.read_csv(path, nrows=3000)
    clean_df = df.drop(columns=[c for c in ALL_LABEL_COLS if c in df.columns])
    csv_text = clean_df.to_csv(index=False)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="hai21_03_clean_sample_no_labels.csv"'},
    )


@app.get("/api/export-predictions")
def api_export_predictions() -> Response:
    if "last_export_csv" not in _CACHE:
        raise HTTPException(status_code=400, detail="No prediction run yet")
    fname = _CACHE.get("last_export_name", "predictions.csv")
    return Response(
        content=_CACHE["last_export_csv"],
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.get("/api/figures/{filename}")
def api_figure(filename: str) -> FileResponse:
    path = FIGURES_DIR / Path(filename).name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Figure not found")
    return FileResponse(path)
