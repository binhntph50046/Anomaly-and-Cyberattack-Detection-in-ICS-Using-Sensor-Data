"""Central configuration for the HAI-21.03 ICS Cyberattack Detection project."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw" / "hai-21.03"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

MODELS_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
METRICS_DIR = RESULTS_DIR / "metrics"
DOCS_DIR = BASE_DIR / "docs"
REPORT_DIR = BASE_DIR / "report"

RANDOM_STATE = 42

HAI_VERSION = "hai-21.03"
HAI_BASE_URL = "https://raw.githubusercontent.com/icsdataset/hai/master/hai-21.03"

# Files used in this project:
# - train1.csv.gz: Pure normal operation (used for EDA & False-Positive validation)
# - test1..test3: Labeled normal + 33 attack scenarios -> Training split
# - test4..test5: Labeled normal + 17 unseen attack scenarios -> Independent Test split
HAI_FILES = [
    "train1.csv.gz",
    "test1.csv.gz",
    "test2.csv.gz",
    "test3.csv.gz",
    "test4.csv.gz",
    "test5.csv.gz",
]

TRAIN_ATTACK_FILES = ["test1.csv.gz", "test2.csv.gz", "test3.csv.gz"]
TEST_ATTACK_FILES = ["test4.csv.gz", "test5.csv.gz"]
NORMAL_VAL_FILES = ["train1.csv.gz"]

TIME_COL = "time"
TARGET_COL = "attack"
SUB_LABEL_COLS = ["attack_P1", "attack_P2", "attack_P3"]
ALL_LABEL_COLS = [TARGET_COL] + SUB_LABEL_COLS

# Sampling limit for SVM/KNN scalability if needed while preserving all attack rows
MAX_SVM_KNN_TRAIN_SAMPLES = 60000
