"""Exploratory Data Analysis (EDA) for HAI-21.03 sensor data."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.config import (
    ALL_LABEL_COLS,
    FIGURES_DIR,
    METRICS_DIR,
    NORMAL_VAL_FILES,
    SUB_LABEL_COLS,
    TARGET_COL,
    TEST_ATTACK_FILES,
    TIME_COL,
    TRAIN_ATTACK_FILES,
)
from src.data_loader import load_csv_files


def summarize_dataframe(df: pd.DataFrame, name: str) -> dict:
    """Compute structural, missing-value, and label-distribution statistics."""
    feature_cols = [c for c in df.columns if c not in ([TIME_COL, "source_file"] + ALL_LABEL_COLS)]
    n_rows = len(df)
    n_missing = int(df[feature_cols].isna().sum().sum())
    n_inf = int(np.isinf(df[feature_cols].select_dtypes(include=[np.number]).to_numpy()).sum())
    n_dups = int(df.duplicated().sum())

    summary = {
        "name": name,
        "rows": n_rows,
        "total_columns": df.shape[1],
        "sensor_features": len(feature_cols),
        "missing_values": n_missing,
        "infinite_values": n_inf,
        "duplicate_rows": n_dups,
        "time_start": str(df[TIME_COL].iloc[0]) if TIME_COL in df.columns else None,
        "time_end": str(df[TIME_COL].iloc[-1]) if TIME_COL in df.columns else None,
    }

    if TARGET_COL in df.columns:
        n_attack = int((df[TARGET_COL] == 1).sum())
        n_normal = int((df[TARGET_COL] == 0).sum())
        summary["normal_rows"] = n_normal
        summary["attack_rows"] = n_attack
        summary["attack_ratio_pct"] = round(100.0 * n_attack / max(n_rows, 1), 3)

    for sub in SUB_LABEL_COLS:
        if sub in df.columns:
            summary[f"{sub}_rows"] = int((df[sub] == 1).sum())

    if "source_file" in df.columns and TARGET_COL in df.columns:
        per_file = {}
        for fname, grp in df.groupby("source_file", sort=False):
            atk = int((grp[TARGET_COL] == 1).sum())
            per_file[fname] = {
                "rows": len(grp),
                "normal": int((grp[TARGET_COL] == 0).sum()),
                "attack": atk,
                "attack_pct": round(100.0 * atk / max(len(grp), 1), 3),
            }
        summary["per_file"] = per_file

    return summary


def count_attack_episodes(df: pd.DataFrame) -> pd.DataFrame:
    """Identify contiguous attack intervals across each source file."""
    episodes = []
    for fname, grp in df.groupby("source_file", sort=False):
        atk = grp[TARGET_COL].to_numpy()
        times = grp[TIME_COL].to_numpy()
        in_ep = False
        start_idx = 0
        for idx, val in enumerate(atk):
            if val == 1 and not in_ep:
                in_ep = True
                start_idx = idx
            elif val == 0 and in_ep:
                in_ep = False
                episodes.append(
                    {
                        "source_file": fname,
                        "start_time": times[start_idx],
                        "end_time": times[idx - 1],
                        "duration_sec": idx - start_idx,
                    }
                )
        if in_ep:
            episodes.append(
                {
                    "source_file": fname,
                    "start_time": times[start_idx],
                    "end_time": times[-1],
                    "duration_sec": len(atk) - start_idx,
                }
            )
    return pd.DataFrame(episodes)


def plot_eda_charts(
    df_all_labeled: pd.DataFrame,
    episodes_df: pd.DataFrame,
    figures_dir: Path = FIGURES_DIR,
) -> None:
    """Generate EDA figures for class distribution, per-file breakdown, and top shifting sensors."""
    figures_dir.mkdir(parents=True, exist_ok=True)

    # 1. Per-file Normal vs Attack bar chart
    per_file = (
        df_all_labeled.groupby(["source_file", TARGET_COL])
        .size()
        .unstack(fill_value=0)
        .reindex(["test1.csv.gz", "test2.csv.gz", "test3.csv.gz", "test4.csv.gz", "test5.csv.gz"])
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(per_file.index))
    width = 0.36
    ax.bar(x - width / 2, per_file[0], width, label="Normal (0)", color="#2e86ab")
    ax.bar(x + width / 2, per_file[1], width, label="Attack (1)", color="#d9534f")
    ax.set_xticks(x)
    ax.set_xticklabels([f.replace(".csv.gz", "") for f in per_file.index])
    ax.set_ylabel("Number of Samples (1 sample/sec)")
    ax.set_title("HAI-21.03 Class Distribution Across Attack Files (test1 - test5)")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for i, (n_val, a_val) in enumerate(zip(per_file[0], per_file[1])):
        ax.text(i - width / 2, n_val, f"{n_val:,}", ha="center", va="bottom", fontsize=8)
        ax.text(i + width / 2, a_val, f"{a_val:,}", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    plt.savefig(figures_dir / "eda_class_distribution.png", dpi=150)
    plt.close(fig)

    # 2. Sub-process attack distribution (P1, P2, P3)
    sub_counts = {col: int((df_all_labeled[col] == 1).sum()) for col in SUB_LABEL_COLS if col in df_all_labeled.columns}
    if sub_counts:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.bar(list(sub_counts.keys()), list(sub_counts.values()), color=["#f0ad4e", "#5cb85c", "#5bc0de"])
        ax.set_ylabel("Attack Samples")
        ax.set_title("HAI-21.03 Attack Samples by Subsystem (P1: Boiler, P2: Turbine, P3: Water)")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        for k, v in sub_counts.items():
            ax.text(k, v, f"{v:,}", ha="center", va="bottom", fontsize=9)
        plt.tight_layout()
        plt.savefig(figures_dir / "eda_subprocess_attacks.png", dpi=150)
        plt.close(fig)

    # 3. Sensor timeline example from test1 showing physical shift during an attack episode
    if not episodes_df.empty:
        feature_cols = [c for c in df_all_labeled.columns if c not in ([TIME_COL, "source_file"] + ALL_LABEL_COLS)]
        normal_means = df_all_labeled[df_all_labeled[TARGET_COL] == 0][feature_cols].mean()
        normal_stds = df_all_labeled[df_all_labeled[TARGET_COL] == 0][feature_cols].std().replace(0, np.nan)
        attack_means = df_all_labeled[df_all_labeled[TARGET_COL] == 1][feature_cols].mean()
        z_shift = ((attack_means - normal_means).abs() / normal_stds).dropna().sort_values(ascending=False)
        top_sensors = list(z_shift.head(4).index)

        sample_df = df_all_labeled[df_all_labeled["source_file"] == "test1.csv.gz"].reset_index(drop=True)
        fig, axes = plt.subplots(len(top_sensors) + 1, 1, figsize=(11, 8), sharex=True)
        for ax_i, col in enumerate(top_sensors):
            axes[ax_i].plot(sample_df.index, sample_df[col], linewidth=0.8, color="#1f4e79")
            axes[ax_i].set_ylabel(col, fontsize=8)
            axes[ax_i].grid(alpha=0.3)
        axes[-1].fill_between(sample_df.index, 0, sample_df[TARGET_COL], color="#d9534f", alpha=0.7)
        axes[-1].set_ylabel("Attack", fontsize=8)
        axes[-1].set_xlabel("Time Step (seconds in test1)")
        fig.suptitle("Top Shifting HAI-21.03 Sensors During Attacks (test1.csv.gz)", fontsize=11)
        plt.tight_layout()
        plt.savefig(figures_dir / "eda_sensor_timeline_test1.png", dpi=150)
        plt.close(fig)


def run_eda() -> None:
    """Execute full EDA pipeline and save JSON summary, episode table, and charts."""
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    df_train_normal = load_csv_files(NORMAL_VAL_FILES)
    df_train_atk = load_csv_files(TRAIN_ATTACK_FILES)
    df_test_atk = load_csv_files(TEST_ATTACK_FILES)
    df_all_labeled = pd.concat([df_train_atk, df_test_atk], ignore_index=True)

    episodes_df = count_attack_episodes(df_all_labeled)
    episodes_df.to_csv(METRICS_DIR / "hai_21_03_attack_episodes.csv", index=False)

    eda_report = {
        "normal_baseline_file": summarize_dataframe(df_train_normal, "Normal Baseline (train1)"),
        "train_split_files": summarize_dataframe(df_train_atk, "Train Split (test1..test3)"),
        "test_split_files": summarize_dataframe(df_test_atk, "Independent Test Split (test4..test5)"),
        "all_labeled_files": summarize_dataframe(df_all_labeled, "All Labeled (test1..test5)"),
        "total_attack_episodes": int(len(episodes_df)),
        "train_attack_episodes": int(episodes_df["source_file"].isin(TRAIN_ATTACK_FILES).sum()),
        "test_attack_episodes": int(episodes_df["source_file"].isin(TEST_ATTACK_FILES).sum()),
    }

    with open(METRICS_DIR / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(eda_report, f, indent=2, ensure_ascii=False)

    plot_eda_charts(df_all_labeled, episodes_df)
    print(json.dumps(eda_report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_eda()
