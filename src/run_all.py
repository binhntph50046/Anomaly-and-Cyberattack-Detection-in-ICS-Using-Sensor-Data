"""End-to-end runner executing download, EDA, baseline training, optimization, and sample prediction."""

from __future__ import annotations

from pathlib import Path

from src.config import RAW_DATA_DIR
from src.data_loader import download_hai_files
from src.eda import run_eda
from src.episode_analysis import main as run_episode_analysis
from src.optimize import run_optimization
from src.predict import predict_file
from src.train import run_baseline


def main() -> None:
    print("=== STEP 1: Verify / Download HAI-21.03 Dataset ===")
    download_hai_files()

    print("\n=== STEP 2: Exploratory Data Analysis (EDA) ===")
    run_eda()

    print("\n=== STEP 3: Train & Evaluate 4 Baseline Models ===")
    run_baseline()

    print("\n=== STEP 4: Feature Engineering, Selection & Hyperparameter Optimization ===")
    run_optimization()

    print("\n=== STEP 5: Demo Inference & Episode-Level Detection on test4 & test5 ===")
    predict_file(Path(RAW_DATA_DIR) / "test4.csv.gz", Path("results/metrics/predictions_test4.csv"))
    predict_file(Path(RAW_DATA_DIR) / "test5.csv.gz", Path("results/metrics/predictions_test5.csv"))
    run_episode_analysis()


if __name__ == "__main__":
    main()
