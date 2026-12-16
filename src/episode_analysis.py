"""Compute episode-level detection statistics on independent test predictions."""

from __future__ import annotations

import pandas as pd

from src.config import METRICS_DIR


def analyze_episodes(pred_files: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Measure how many contiguous ground-truth attack episodes receive at least one alert."""
    rows = []
    ep_id = 0
    for fname, df in pred_files.items():
        actual = df["actual_label"].to_numpy()
        pred = df["predicted_label"].to_numpy()
        times = df["time"].to_numpy()

        in_ep = False
        start = 0
        for idx, val in enumerate(actual):
            if val == 1 and not in_ep:
                in_ep = True
                start = idx
            elif val == 0 and in_ep:
                in_ep = False
                ep_id += 1
                hits = int((pred[start:idx] == 1).sum())
                dur = idx - start
                rows.append(
                    {
                        "episode_id": ep_id,
                        "source_file": fname,
                        "start_time": times[start],
                        "end_time": times[idx - 1],
                        "duration_sec": dur,
                        "detected_seconds": hits,
                        "coverage_pct": round(100.0 * hits / dur, 2),
                        "detected": hits > 0,
                    }
                )
        if in_ep:
            ep_id += 1
            hits = int((pred[start:] == 1).sum())
            dur = len(actual) - start
            rows.append(
                {
                    "episode_id": ep_id,
                    "source_file": fname,
                    "start_time": times[start],
                    "end_time": times[-1],
                    "duration_sec": dur,
                    "detected_seconds": hits,
                    "coverage_pct": round(100.0 * hits / dur, 2),
                    "detected": hits > 0,
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    pred4 = pd.read_csv(METRICS_DIR / "predictions_test4.csv")
    pred5 = pd.read_csv(METRICS_DIR / "predictions_test5.csv")
    ep_df = analyze_episodes({"test4.csv.gz": pred4, "test5.csv.gz": pred5})
    out_path = METRICS_DIR / "episode_detection_test4_test5.csv"
    ep_df.to_csv(out_path, index=False)

    n_total = len(ep_df)
    n_det = int(ep_df["detected"].sum())
    print(f"Episode-level Detection Rate: {n_det}/{n_total} ({100.0 * n_det / max(n_total, 1):.1f}%)")
    print(ep_df.to_string(index=False))


if __name__ == "__main__":
    main()
