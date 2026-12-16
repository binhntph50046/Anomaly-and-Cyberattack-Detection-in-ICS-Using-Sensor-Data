"""Preprocessing pipeline for HAI-21.03 sensor data (leakage-free)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.preprocessing import StandardScaler

from src.config import ALL_LABEL_COLS, RANDOM_STATE, TARGET_COL, TIME_COL


@dataclass
class PreparedData:
    """Container for preprocessed train, test, and pure-normal validation splits."""

    X_train: np.ndarray
    y_train: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    X_normal_val: np.ndarray | None
    feature_names: list[str]
    scaler: StandardScaler
    dropped_constant_cols: list[str]


def get_sensor_feature_columns(df: pd.DataFrame) -> list[str]:
    """Return numeric sensor/actuator column names excluding time, metadata, and labels."""
    excluded = {TIME_COL, "source_file", *ALL_LABEL_COLS}
    return [c for c in df.columns if c not in excluded]


def clean_sensor_frame(
    df: pd.DataFrame,
    feature_cols: Sequence[str],
    fill_medians: pd.Series | None = None,
) -> tuple[pd.DataFrame, pd.Series]:
    """Replace infinities, forward/backward fill within each file, and fallback to train medians."""
    cleaned = df.copy()
    feat_df = cleaned[list(feature_cols)].replace([np.inf, -np.inf], np.nan)

    if "source_file" in cleaned.columns:
        feat_df = feat_df.groupby(cleaned["source_file"], sort=False).ffill().bfill()
    else:
        feat_df = feat_df.ffill().bfill()

    if fill_medians is None:
        fill_medians = feat_df.median().fillna(0.0)

    feat_df = feat_df.fillna(fill_medians)
    cleaned[list(feature_cols)] = feat_df
    return cleaned, fill_medians


def prepare_datasets(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    normal_val_df: pd.DataFrame | None = None,
    feature_cols: Sequence[str] | None = None,
) -> PreparedData:
    """Clean, filter constant sensors, and standardize features using Train-only statistics."""
    if feature_cols is None:
        feature_cols = get_sensor_feature_columns(train_df)

    train_clean, train_medians = clean_sensor_frame(train_df, feature_cols)
    test_clean, _ = clean_sensor_frame(test_df, feature_cols, fill_medians=train_medians)

    # Drop zero-variance columns determined solely from training data
    train_stds = train_clean[list(feature_cols)].std()
    constant_cols = [c for c in feature_cols if pd.isna(train_stds[c]) or train_stds[c] == 0.0]
    active_cols = [c for c in feature_cols if c not in constant_cols]

    scaler = StandardScaler()
    X_train = scaler.fit_transform(train_clean[active_cols].to_numpy(dtype=np.float32))
    y_train = train_clean[TARGET_COL].to_numpy(dtype=np.int64)

    X_test = scaler.transform(test_clean[active_cols].to_numpy(dtype=np.float32))
    y_test = test_clean[TARGET_COL].to_numpy(dtype=np.int64)

    X_normal_val = None
    if normal_val_df is not None:
        norm_clean, _ = clean_sensor_frame(normal_val_df, feature_cols, fill_medians=train_medians)
        X_normal_val = scaler.transform(norm_clean[active_cols].to_numpy(dtype=np.float32))

    return PreparedData(
        X_train=X_train,
        y_train=y_train,
        X_test=X_test,
        y_test=y_test,
        X_normal_val=X_normal_val,
        feature_names=active_cols,
        scaler=scaler,
        dropped_constant_cols=constant_cols,
    )


def stratified_subsample(
    X: np.ndarray,
    y: np.ndarray,
    max_samples: int,
    random_state: int = RANDOM_STATE,
) -> tuple[np.ndarray, np.ndarray]:
    """Return a stratified subset preserving exact class proportions when dataset exceeds max_samples."""
    if len(y) <= max_samples:
        return X, y
    splitter = StratifiedShuffleSplit(n_splits=1, train_size=max_samples, random_state=random_state)
    idx, _ = next(splitter.split(X, y))
    return X[idx], y[idx]
