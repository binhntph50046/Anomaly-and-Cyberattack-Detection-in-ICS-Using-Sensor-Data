"""CLI inference script for classifying new HAI-21.03 sensor CSV files."""

from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.config import MODELS_DIR, TARGET_COL, TIME_COL
from src.feature_engineering import add_temporal_features
from src.preprocessing import clean_sensor_frame


def predict_file(input_path: Path, output_path: Path | None = None) -> pd.DataFrame:
    """Load saved best model & metadata, classify each timestamp, and summarize alerts."""
    model = joblib.load(MODELS_DIR / "best_model.joblib")
    meta = joblib.load(MODELS_DIR / "best_pipeline_meta.joblib")

    df = pd.read_csv(input_path)
    df["source_file"] = input_path.name

    df_fe, _ = add_temporal_features(
        df,
        meta["base_sensor_cols"],
        rolling_window=meta["rolling_window"],
        baseline_window=meta.get("baseline_window", 30),
    )
    active_cols = meta["all_engineered_cols"]
    df_clean, _ = clean_sensor_frame(df_fe, active_cols)

    X_scaled = meta["scaler"].transform(df_clean[active_cols].to_numpy(dtype=np.float32))
    X_sel = X_scaled[:, meta["selected_indices"]]
    preds = model.predict(X_sel)

    out_df = pd.DataFrame(
        {
            "time": df[TIME_COL] if TIME_COL in df.columns else np.arange(len(df)),
            "predicted_label": preds,
            "predicted_status": np.where(preds == 1, "Attack", "Normal"),
        }
    )
    if TARGET_COL in df.columns:
        out_df["actual_label"] = df[TARGET_COL]

    n_total = len(out_df)
    n_attack = int((preds == 1).sum())
    print(f"Model: {meta['model_name']} | File: {input_path.name}")
    print(f"Total samples: {n_total:,} | Normal: {n_total - n_attack:,} | Attack alerts: {n_attack:,} ({100.0 * n_attack / max(n_total, 1):.2f}%)")

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        out_df.to_csv(output_path, index=False)
        print(f"Predictions saved to: {output_path}")

    return out_df


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect cyberattacks in HAI-21.03 sensor CSV data.")
    parser.add_argument("--input", required=True, type=Path, help="Path to input .csv or .csv.gz file")
    parser.add_argument("--output", default=None, type=Path, help="Optional path to save predictions CSV")
    args = parser.parse_args()
    predict_file(args.input, args.output)


if __name__ == "__main__":
    main()
