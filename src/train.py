"""Baseline training script for the 4 ML algorithms on HAI-21.03."""

from __future__ import annotations

import time
from typing import Any

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from src.config import (
    FIGURES_DIR,
    MAX_SVM_KNN_TRAIN_SAMPLES,
    METRICS_DIR,
    MODELS_DIR,
    NORMAL_VAL_FILES,
    PROCESSED_DATA_DIR,
    RANDOM_STATE,
    TEST_ATTACK_FILES,
    TRAIN_ATTACK_FILES,
)
from src.data_loader import load_csv_files
from src.evaluate import evaluate_model, save_experiment_outputs
from src.preprocessing import prepare_datasets, stratified_subsample


def build_baseline_models() -> dict[str, Any]:
    """Return the 4 core ML models specified in the thesis proposal."""
    return {
        "Decision Tree": DecisionTreeClassifier(random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, random_state=RANDOM_STATE, n_jobs=-1
        ),
        "SVM": SVC(kernel="rbf", C=1.0, gamma="scale", random_state=RANDOM_STATE),
        "KNN": KNeighborsClassifier(n_neighbors=5, n_jobs=-1),
    }


def run_baseline(train_sample_limit: int = MAX_SVM_KNN_TRAIN_SAMPLES) -> None:
    """Load raw HAI-21.03 data, preprocess, and evaluate the 4 baseline models."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/4] Loading HAI-21.03 files...")
    train_df = load_csv_files(TRAIN_ATTACK_FILES)
    test_df = load_csv_files(TEST_ATTACK_FILES)
    normal_val_df = load_csv_files(NORMAL_VAL_FILES)

    print("[2/4] Preprocessing & standardizing features (fit on Train only)...")
    prepared = prepare_datasets(train_df, test_df, normal_val_df=normal_val_df)
    print(
        f"Active features: {len(prepared.feature_names)} "
        f"(dropped {len(prepared.dropped_constant_cols)} constant columns: {prepared.dropped_constant_cols})"
    )

    # Fair 4-model training subset preserving exact class proportions
    X_tr_sub, y_tr_sub = stratified_subsample(
        prepared.X_train, prepared.y_train, max_samples=train_sample_limit, random_state=RANDOM_STATE
    )
    print(
        f"Training samples (fair 4-model split): {len(y_tr_sub):,} "
        f"(full train: {len(prepared.y_train):,}), Independent test: {len(prepared.y_test):,}"
    )

    joblib.dump(
        {
            "scaler": prepared.scaler,
            "feature_names": prepared.feature_names,
            "dropped_constant_cols": prepared.dropped_constant_cols,
        },
        MODELS_DIR / "baseline_preprocess.joblib",
    )

    print("[3/4] Training & evaluating 4 baseline models...")
    models = build_baseline_models()
    metrics_list = []
    cms = {}

    for name, model in models.items():
        print(f"  -> Training {name}...")
        t0 = time.perf_counter()
        model.fit(X_tr_sub, y_tr_sub)
        train_time = time.perf_counter() - t0

        metrics, cm = evaluate_model(
            model=model,
            model_name=name,
            X_test=prepared.X_test,
            y_test=prepared.y_test,
            train_time_sec=train_time,
            X_normal_val=prepared.X_normal_val,
        )
        metrics["train_samples"] = int(len(y_tr_sub))
        metrics["num_features"] = len(prepared.feature_names)
        metrics_list.append(metrics)
        cms[name] = cm

        slug = name.lower().replace(" ", "_")
        joblib.dump(model, MODELS_DIR / f"baseline_{slug}.joblib")
        print(
            f"     Acc={metrics['accuracy']:.4f} | Prec={metrics['precision']:.4f} | "
            f"Rec={metrics['recall']:.4f} | F1={metrics['f1_score']:.4f} | "
            f"FPR={metrics['false_positive_rate_pct']:.3f}% | "
            f"Train={metrics['train_time_sec']}s | Pred={metrics['predict_time_sec']}s"
        )

    print("[4/4] Saving baseline metrics & plots...")
    summary_df = save_experiment_outputs(
        metrics_list=metrics_list,
        cms=cms,
        tag="baseline",
        metrics_dir=METRICS_DIR,
        figures_dir=FIGURES_DIR,
    )
    print("\n=== BASELINE SUMMARY ===")
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    run_baseline()
