"""Model improvement pipeline: temporal/residual features, selection, and file-grouped CV tuning."""

from __future__ import annotations

import time
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, StratifiedShuffleSplit, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from src.config import (
    FIGURES_DIR,
    MAX_SVM_KNN_TRAIN_SAMPLES,
    METRICS_DIR,
    MODELS_DIR,
    NORMAL_VAL_FILES,
    RANDOM_STATE,
    TEST_ATTACK_FILES,
    TRAIN_ATTACK_FILES,
)
from src.data_loader import load_csv_files
from src.evaluate import evaluate_model, save_experiment_outputs
from src.feature_engineering import add_temporal_features
from src.preprocessing import get_sensor_feature_columns, prepare_datasets


def stratified_subsample_with_groups(
    X: np.ndarray,
    y: np.ndarray,
    groups: np.ndarray,
    max_samples: int,
    random_state: int = RANDOM_STATE,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Stratified subsample keeping exact class ratio and group labels aligned."""
    if len(y) <= max_samples:
        return X, y, groups
    splitter = StratifiedShuffleSplit(n_splits=1, train_size=max_samples, random_state=random_state)
    idx, _ = next(splitter.split(X, y))
    return X[idx], y[idx], groups[idx]


def select_top_features(
    X_train: np.ndarray,
    y_train: np.ndarray,
    feature_names: list[str],
    top_k: int = 60,
    prefer_regime_invariant: bool = True,
) -> tuple[np.ndarray, list[str], np.ndarray]:
    """Rank features by Random Forest Gini importance on training data and keep top_k."""
    candidate_mask = np.ones(len(feature_names), dtype=bool)
    if prefer_regime_invariant:
        # Prefer temporal dynamics and D-Z residuals over slowly drifting raw absolute levels
        inv_mask = np.array(
            [("__diff1" in f or "__rstd" in f or "__dev" in f or "_DZ_err" in f) for f in feature_names],
            dtype=bool,
        )
        if inv_mask.sum() >= top_k:
            candidate_mask = inv_mask

    cand_indices = np.where(candidate_mask)[0]
    selector_rf = RandomForestClassifier(
        n_estimators=100,
        max_depth=14,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    selector_rf.fit(X_train[:, cand_indices], y_train)
    cand_imp = selector_rf.feature_importances_

    full_importances = np.zeros(len(feature_names), dtype=np.float64)
    full_importances[cand_indices] = cand_imp

    top_indices = cand_indices[np.argsort(cand_imp)[::-1][: min(top_k, len(cand_indices))]]
    selected_names = [feature_names[i] for i in top_indices]
    return top_indices, selected_names, full_importances


def tune_best_candidate(
    name: str,
    candidates: list[tuple[str, Any]],
    X_tr: np.ndarray,
    y_tr: np.ndarray,
    groups: np.ndarray,
) -> tuple[str, Any, float]:
    """Select candidate with highest Leave-One-File-Out (GroupKFold) F1-score."""
    n_groups = len(np.unique(groups))
    cv = GroupKFold(n_splits=n_groups)
    best_desc = ""
    best_model = None
    best_score = -1.0

    for desc, est in candidates:
        scores = cross_val_score(est, X_tr, y_tr, groups=groups, cv=cv, scoring="f1", n_jobs=-1)
        mean_f1 = float(np.mean(scores))
        print(f"    GroupCV {name} [{desc}] -> F1={mean_f1:.4f}", flush=True)
        if mean_f1 > best_score:
            best_score = mean_f1
            best_desc = desc
            best_model = est

    return best_desc, best_model, best_score


def plot_before_after(baseline_df: pd.DataFrame, optimized_df: pd.DataFrame) -> None:
    """Plot F1-score and False Positive Rate comparison before and after optimization."""
    merged = baseline_df[["model", "f1_score", "recall", "false_positive_rate_pct"]].merge(
        optimized_df[["model", "f1_score", "recall", "false_positive_rate_pct"]],
        on="model",
        suffixes=("_base", "_opt"),
    )

    x = np.arange(len(merged))
    w = 0.34
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))

    ax1.bar(x - w / 2, merged["f1_score_base"], w, label="Baseline", color="#8da9c4")
    ax1.bar(x + w / 2, merged["f1_score_opt"], w, label="Optimized", color="#1d3557")
    ax1.set_xticks(x)
    ax1.set_xticklabels(merged["model"], rotation=15, ha="right")
    ax1.set_ylim(0, 1.1)
    ax1.set_ylabel("F1-score")
    ax1.set_title("F1-score: Baseline vs Optimized")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for i, (b, o) in enumerate(zip(merged["f1_score_base"], merged["f1_score_opt"])):
        ax1.text(i - w / 2, b + 0.01, f"{b:.3f}", ha="center", va="bottom", fontsize=8)
        ax1.text(i + w / 2, o + 0.01, f"{o:.3f}", ha="center", va="bottom", fontsize=8)

    ax2.bar(x - w / 2, merged["false_positive_rate_pct_base"], w, label="Baseline", color="#f4a261")
    ax2.bar(x + w / 2, merged["false_positive_rate_pct_opt"], w, label="Optimized", color="#e63946")
    ax2.set_xticks(x)
    ax2.set_xticklabels(merged["model"], rotation=15, ha="right")
    ax2.set_ylabel("False Positive Rate (%)")
    ax2.set_title("False Positive Rate (%): Lower is Better")
    ax2.legend()
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for i, (b, o) in enumerate(zip(merged["false_positive_rate_pct_base"], merged["false_positive_rate_pct_opt"])):
        ax2.text(i - w / 2, b + 0.05, f"{b:.2f}%", ha="center", va="bottom", fontsize=8)
        ax2.text(i + w / 2, o + 0.05, f"{o:.2f}%", ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "baseline_vs_optimized.png", dpi=150)
    plt.close(fig)


def plot_top_feature_importances(
    feature_names: list[str], importances: np.ndarray, top_n: int = 15
) -> None:
    """Save horizontal bar chart of top sensor/temporal features."""
    idx = np.argsort(importances)[::-1][:top_n][::-1]
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    ax.barh([feature_names[i] for i in idx], importances[idx], color="#2a9d8f")
    ax.set_xlabel("Gini Importance")
    ax.set_title(f"Top {top_n} Most Informative Regime-Invariant HAI-21.03 Features")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "top_feature_importances.png", dpi=150)
    plt.close(fig)


def run_optimization(
    train_sample_limit: int = MAX_SVM_KNN_TRAIN_SAMPLES,
    top_k_features: int = 50,
    rolling_window: int = 5,
    baseline_window: int = 30,
) -> None:
    """Execute temporal/residual feature engineering, selection, GroupCV tuning, and comparison."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading HAI-21.03 & generating temporal/residual sensor features...", flush=True)
    train_df = load_csv_files(TRAIN_ATTACK_FILES)
    test_df = load_csv_files(TEST_ATTACK_FILES)
    normal_val_df = load_csv_files(NORMAL_VAL_FILES)
    train_groups = train_df["source_file"].to_numpy()

    base_sensor_cols = get_sensor_feature_columns(train_df)
    train_fe, all_cols = add_temporal_features(
        train_df, base_sensor_cols, rolling_window=rolling_window, baseline_window=baseline_window
    )
    test_fe, _ = add_temporal_features(
        test_df, base_sensor_cols, rolling_window=rolling_window, baseline_window=baseline_window
    )
    norm_fe, _ = add_temporal_features(
        normal_val_df, base_sensor_cols, rolling_window=rolling_window, baseline_window=baseline_window
    )

    print("[2/5] Standardizing engineered features (Train-only fit)...", flush=True)
    prepared = prepare_datasets(train_fe, test_fe, normal_val_df=norm_fe, feature_cols=all_cols)

    X_tr_sub, y_tr_sub, grp_sub = stratified_subsample_with_groups(
        prepared.X_train,
        prepared.y_train,
        train_groups,
        max_samples=train_sample_limit,
        random_state=RANDOM_STATE,
    )

    print(f"[3/5] Selecting top {top_k_features} regime-invariant features from {len(prepared.feature_names)}...", flush=True)
    top_idx, selected_names, importances = select_top_features(
        X_tr_sub, y_tr_sub, prepared.feature_names, top_k=top_k_features, prefer_regime_invariant=True
    )
    plot_top_feature_importances(prepared.feature_names, importances, top_n=15)

    X_tr_sel = X_tr_sub[:, top_idx]
    X_tr_cv_sel, y_tr_cv, grp_cv = stratified_subsample_with_groups(
        X_tr_sel, y_tr_sub, grp_sub, max_samples=25000, random_state=RANDOM_STATE
    )
    X_tr_full_sel = prepared.X_train[:, top_idx]
    X_te_sel = prepared.X_test[:, top_idx]
    X_norm_sel = prepared.X_normal_val[:, top_idx] if prepared.X_normal_val is not None else None

    candidate_grid: dict[str, list[tuple[str, Any]]] = {
        "Decision Tree": [
            ("depth=10, leaf=10", DecisionTreeClassifier(max_depth=10, min_samples_leaf=10, random_state=RANDOM_STATE)),
            ("depth=15, leaf=5", DecisionTreeClassifier(max_depth=15, min_samples_leaf=5, random_state=RANDOM_STATE)),
            ("depth=12, balanced", DecisionTreeClassifier(max_depth=12, min_samples_leaf=10, class_weight="balanced", random_state=RANDOM_STATE)),
        ],
        "Random Forest": [
            ("n=150, depth=16, leaf=3", RandomForestClassifier(n_estimators=150, max_depth=16, min_samples_leaf=3, random_state=RANDOM_STATE, n_jobs=-1)),
            ("n=200, depth=20, balanced_sub", RandomForestClassifier(n_estimators=200, max_depth=20, min_samples_leaf=3, class_weight="balanced_subsample", random_state=RANDOM_STATE, n_jobs=-1)),
        ],
        "SVM": [
            ("C=2, rbf", SVC(C=2.0, kernel="rbf", gamma="scale", random_state=RANDOM_STATE)),
            ("C=5, rbf", SVC(C=5.0, kernel="rbf", gamma="scale", random_state=RANDOM_STATE)),
        ],
        "KNN": [
            ("k=5, distance", KNeighborsClassifier(n_neighbors=5, weights="distance", n_jobs=-1)),
            ("k=9, distance", KNeighborsClassifier(n_neighbors=9, weights="distance", n_jobs=-1)),
        ],
    }

    print("[4/5] Tuning with Leave-One-File-Out CV & evaluating optimized models...", flush=True)
    metrics_list = []
    cms = {}
    best_overall_name = ""
    best_overall_f1 = -1.0
    best_overall_model = None

    for name, candidates in candidate_grid.items():
        print(f"  -> Tuning {name}...", flush=True)
        if name in {"Decision Tree", "Random Forest"}:
            X_cv, y_cv, g_cv = X_tr_sel, y_tr_sub, grp_sub
        else:
            X_cv, y_cv, g_cv = X_tr_cv_sel, y_tr_cv, grp_cv

        best_desc, best_est, cv_f1 = tune_best_candidate(name, candidates, X_cv, y_cv, g_cv)

        if name in {"Decision Tree", "Random Forest"}:
            X_fit, y_fit = X_tr_full_sel, prepared.y_train
        else:
            X_fit, y_fit = X_tr_sel, y_tr_sub

        t0 = time.perf_counter()
        best_est.fit(X_fit, y_fit)
        train_time = time.perf_counter() - t0

        metrics, cm = evaluate_model(
            model=best_est,
            model_name=name,
            X_test=X_te_sel,
            y_test=prepared.y_test,
            train_time_sec=train_time,
            X_normal_val=X_norm_sel,
        )
        metrics["best_params"] = best_desc
        metrics["cv_f1"] = round(cv_f1, 4)
        metrics["train_samples"] = int(len(y_fit))
        metrics["num_features"] = len(selected_names)
        metrics_list.append(metrics)
        cms[name] = cm

        slug = name.lower().replace(" ", "_")
        joblib.dump(best_est, MODELS_DIR / f"optimized_{slug}.joblib")
        print(
            f"     Best [{best_desc}] | Acc={metrics['accuracy']:.4f} | Prec={metrics['precision']:.4f} | "
            f"Rec={metrics['recall']:.4f} | F1={metrics['f1_score']:.4f} | "
            f"FPR={metrics['false_positive_rate_pct']:.3f}%",
            flush=True,
        )

        if metrics["f1_score"] > best_overall_f1:
            best_overall_f1 = metrics["f1_score"]
            best_overall_name = name
            best_overall_model = best_est

    print("[5/5] Saving optimized results & best deployment artifact...", flush=True)
    opt_df = save_experiment_outputs(
        metrics_list=metrics_list,
        cms=cms,
        tag="optimized",
        metrics_dir=METRICS_DIR,
        figures_dir=FIGURES_DIR,
    )

    joblib.dump(best_overall_model, MODELS_DIR / "best_model.joblib")
    joblib.dump(
        {
            "model_name": best_overall_name,
            "base_sensor_cols": base_sensor_cols,
            "all_engineered_cols": prepared.feature_names,
            "scaler": prepared.scaler,
            "selected_indices": top_idx,
            "selected_features": selected_names,
            "rolling_window": rolling_window,
            "baseline_window": baseline_window,
            "dropped_constant_cols": prepared.dropped_constant_cols,
        },
        MODELS_DIR / "best_pipeline_meta.joblib",
    )

    baseline_csv = METRICS_DIR / "baseline_metrics.csv"
    if baseline_csv.exists():
        base_df = pd.read_csv(baseline_csv)
        plot_before_after(base_df, opt_df)

    print(f"\n=== OPTIMIZED SUMMARY (Best Model: {best_overall_name}, F1={best_overall_f1:.4f}) ===", flush=True)
    print(opt_df.to_string(index=False), flush=True)


if __name__ == "__main__":
    run_optimization()
