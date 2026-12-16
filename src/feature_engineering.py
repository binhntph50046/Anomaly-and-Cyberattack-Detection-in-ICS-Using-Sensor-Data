"""Domain-motivated temporal and control-residual feature engineering for ICS sensors."""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd


def add_temporal_features(
    df: pd.DataFrame,
    sensor_cols: Sequence[str],
    rolling_window: int = 5,
    baseline_window: int = 30,
) -> tuple[pd.DataFrame, list[str]]:
    """Add short-window temporal dynamics and demand-vs-actual residuals within each file.

    Features added:
    - `<col>__diff1`: 1-second rate of change inside each continuous run
    - `<col>__rstd<W>`: local rolling standard deviation over `rolling_window` seconds
    - `<col>__dev<B>`: local deviation from `baseline_window`-second moving average (regime-invariant)
    - `<prefix>_DZ_err`: control-loop tracking residual (`<prefix>D - <prefix>Z`) for paired valve/pump tags
    """
    out = df.copy()
    group_key = out["source_file"] if "source_file" in out.columns else pd.Series(0, index=out.index)

    new_cols: list[str] = []
    extra_frames: list[pd.DataFrame] = []

    grouped = out[list(sensor_cols)].groupby(group_key, sort=False)

    diff_df = grouped.diff().fillna(0.0).astype(np.float32)
    diff_df.columns = [f"{c}__diff1" for c in sensor_cols]
    new_cols.extend(diff_df.columns)
    extra_frames.append(diff_df)

    roll_std_df = (
        grouped.rolling(window=rolling_window, min_periods=1)
        .std()
        .reset_index(level=0, drop=True)
        .fillna(0.0)
        .astype(np.float32)
    )
    roll_std_df.columns = [f"{c}__rstd{rolling_window}" for c in sensor_cols]
    new_cols.extend(roll_std_df.columns)
    extra_frames.append(roll_std_df)

    roll_mean_df = (
        grouped.rolling(window=baseline_window, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
        .astype(np.float32)
    )
    dev_df = (out[list(sensor_cols)].astype(np.float32) - roll_mean_df).fillna(0.0).astype(np.float32)
    dev_df.columns = [f"{c}__dev{baseline_window}" for c in sensor_cols]
    new_cols.extend(dev_df.columns)
    extra_frames.append(dev_df)

    # Control-loop demand (D) vs actual feedback (Z) residuals
    sensor_set = set(sensor_cols)
    dz_data: dict[str, np.ndarray] = {}
    for col in sensor_cols:
        if col.endswith("D"):
            z_col = f"{col[:-1]}Z"
            if z_col in sensor_set:
                err_name = f"{col[:-1]}_DZ_err"
                dz_data[err_name] = (out[col].astype(np.float32) - out[z_col].astype(np.float32)).to_numpy()
    if dz_data:
        dz_df = pd.DataFrame(dz_data, index=out.index)
        new_cols.extend(dz_df.columns)
        extra_frames.append(dz_df)

    combined = pd.concat([out, *extra_frames], axis=1)
    all_feature_cols = list(sensor_cols) + new_cols
    return combined, all_feature_cols
