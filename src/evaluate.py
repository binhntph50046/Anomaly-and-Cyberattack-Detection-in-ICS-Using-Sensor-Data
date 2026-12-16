"""Evaluation helpers: metrics, Confusion Matrix, timing, and comparative charts."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_model(
    model: Any,
    model_name: str,
    X_test: np.ndarray,
    y_test: np.ndarray,
    train_time_sec: float,
    X_normal_val: np.ndarray | None = None,
) -> tuple[dict[str, Any], np.ndarray]:
    """Run prediction, measure inference latency, and compute thesis evaluation metrics."""
    t0 = time.perf_counter()
    y_pred = model.predict(X_test)
    predict_time_sec = time.perf_counter() - t0

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    tn, fp, fn, tp = [int(v) for v in cm.ravel()]

    fpr = fp / max(fp + tn, 1)
    fnr = fn / max(fn + tp, 1)

    metrics: dict[str, Any] = {
        "model": model_name,
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "false_positive_rate_pct": round(100.0 * fpr, 4),
        "false_negative_rate_pct": round(100.0 * fnr, 4),
        "train_time_sec": round(float(train_time_sec), 3),
        "predict_time_sec": round(float(predict_time_sec), 3),
        "samples_per_sec": round(len(y_test) / max(predict_time_sec, 1e-6), 1),
    }

    if X_normal_val is not None:
        y_norm_pred = model.predict(X_normal_val)
        norm_fp = int((y_norm_pred == 1).sum())
        metrics["normal_val_samples"] = int(len(X_normal_val))
        metrics["normal_val_false_positives"] = norm_fp
        metrics["normal_val_fpr_pct"] = round(100.0 * norm_fp / max(len(X_normal_val), 1), 4)

    return metrics, cm


def plot_confusion_matrices(
    cms: dict[str, np.ndarray],
    save_path: Path,
    title_prefix: str = "Confusion Matrix",
) -> None:
    """Plot a 2x2 grid of confusion matrices for the evaluated ML models."""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    n = len(cms)
    cols = 2
    rows = (n + 1) // 2
    fig, axes = plt.subplots(rows, cols, figsize=(10, 4.4 * rows))
    axes_flat = np.atleast_1d(axes).ravel()

    for ax, (name, cm) in zip(axes_flat, cms.items()):
        im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
        ax.set_title(f"{title_prefix}: {name}", fontsize=10)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Normal (0)", "Attack (1)"])
        ax.set_yticklabels(["Normal (0)", "Attack (1)"])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")

        thresh = cm.max() / 2.0 if cm.max() > 0 else 0.5
        for i in range(2):
            for j in range(2):
                ax.text(
                    j,
                    i,
                    f"{cm[i, j]:,}",
                    ha="center",
                    va="center",
                    color="white" if cm[i, j] > thresh else "black",
                    fontsize=10,
                    fontweight="bold",
                )
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    for ax in axes_flat[n:]:
        ax.axis("off")

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close(fig)


def plot_model_comparison(
    results_df: pd.DataFrame,
    save_path: Path,
    title: str = "Model Performance Comparison on HAI-21.03",
) -> None:
    """Generate side-by-side bar charts for classification metrics and runtime."""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    metric_cols = ["accuracy", "precision", "recall", "f1_score"]
    models = results_df["model"].tolist()
    x = np.arange(len(models))
    width = 0.18

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    colors = ["#2e86ab", "#5cb85c", "#f0ad4e", "#d9534f"]
    for idx, (col, color) in enumerate(zip(metric_cols, colors)):
        offset = (idx - 1.5) * width
        bars = ax1.bar(x + offset, results_df[col], width, label=col.replace("_", " ").title(), color=color)
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.01, f"{h:.3f}", ha="center", va="bottom", fontsize=7)

    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=15, ha="right")
    ax1.set_ylim(0, 1.12)
    ax1.set_ylabel("Score")
    ax1.set_title("Accuracy, Precision, Recall, F1-score")
    ax1.legend(loc="lower right", fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    w2 = 0.32
    ax2.bar(x - w2 / 2, results_df["train_time_sec"], w2, label="Train Time (s)", color="#4a6fa5")
    ax2.bar(x + w2 / 2, results_df["predict_time_sec"], w2, label="Predict Time (s)", color="#e07a5f")
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=15, ha="right")
    ax2.set_ylabel("Seconds")
    ax2.set_title("Training & Prediction Runtime")
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    fig.suptitle(title, fontsize=12)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close(fig)


def save_experiment_outputs(
    metrics_list: list[dict[str, Any]],
    cms: dict[str, np.ndarray],
    tag: str,
    metrics_dir: Path,
    figures_dir: Path,
) -> pd.DataFrame:
    """Save CSV/JSON metrics table and diagnostic plots for a training run."""
    metrics_dir.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(metrics_list)
    df.to_csv(metrics_dir / f"{tag}_metrics.csv", index=False)
    with open(metrics_dir / f"{tag}_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics_list, f, indent=2, ensure_ascii=False)

    plot_confusion_matrices(cms, figures_dir / f"{tag}_confusion_matrices.png", title_prefix=tag.upper())
    plot_model_comparison(df, figures_dir / f"{tag}_comparison.png", title=f"{tag.upper()} Comparison on HAI-21.03")
    return df
