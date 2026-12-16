"""Automated smoke and integrity tests for preprocessing and feature engineering."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.feature_engineering import add_temporal_features
from src.preprocessing import prepare_datasets


def test_leakage_free_preprocessing() -> None:
    train_df = pd.DataFrame(
        {
            "time": ["t1", "t2", "t3", "t4"],
            "s1": [10.0, 20.0, np.nan, 40.0],
            "s_const": [5.0, 5.0, 5.0, 5.0],
            "attack": [0, 0, 1, 1],
            "source_file": ["f1", "f1", "f1", "f1"],
        }
    )
    test_df = pd.DataFrame(
        {
            "time": ["t5", "t6"],
            "s1": [1000.0, 2000.0],
            "s_const": [5.0, 5.0],
            "attack": [0, 1],
            "source_file": ["f2", "f2"],
        }
    )

    prepared = prepare_datasets(train_df, test_df)
    assert prepared.feature_names == ["s1"]
    assert prepared.dropped_constant_cols == ["s_const"]
    # Train statistics must NOT be affected by extreme test values (1000, 2000)
    assert np.isclose(prepared.X_train.mean(), 0.0, atol=1e-5)
    assert prepared.X_test.max() > 10.0


def test_temporal_features_respect_file_boundaries() -> None:
    df = pd.DataFrame(
        {
            "P1_VALD": [1.0, 3.0, 100.0, 104.0],
            "P1_VALZ": [1.0, 2.0, 100.0, 100.0],
            "source_file": ["fileA", "fileA", "fileB", "fileB"],
        }
    )
    fe_df, cols = add_temporal_features(df, ["P1_VALD", "P1_VALZ"], rolling_window=3, baseline_window=3)
    assert "P1_VALD__diff1" in cols
    assert "P1_VALD__rstd3" in cols
    assert "P1_VALD__dev3" in cols
    assert "P1_VAL_DZ_err" in cols
    # First row of fileB (index 2) must NOT subtract fileA's last value (3.0)
    assert fe_df.loc[2, "P1_VALD__diff1"] == 0.0
    assert fe_df.loc[1, "P1_VALD__diff1"] == 2.0
    assert fe_df.loc[3, "P1_VALD__diff1"] == 4.0
    assert fe_df.loc[3, "P1_VAL_DZ_err"] == 4.0


if __name__ == "__main__":
    test_leakage_free_preprocessing()
    test_temporal_features_respect_file_boundaries()
    print("All pipeline integrity tests passed!")
