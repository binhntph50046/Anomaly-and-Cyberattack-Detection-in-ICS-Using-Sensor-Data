"""Download and load HAI-21.03 CSV sensor datasets."""

from __future__ import annotations

import urllib.request
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.config import HAI_BASE_URL, HAI_FILES, RAW_DATA_DIR


def download_hai_files(
    files: Iterable[str] = HAI_FILES,
    dest_dir: Path = RAW_DATA_DIR,
    force: bool = False,
) -> list[Path]:
    """Download official HAI-21.03 .csv.gz files if missing locally."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    downloaded: list[Path] = []
    for fname in files:
        target = dest_dir / fname
        if target.exists() and target.stat().st_size > 0 and not force:
            print(f"[SKIP] {fname} already exists ({target.stat().st_size / 1e6:.2f} MB)")
            downloaded.append(target)
            continue
        url = f"{HAI_BASE_URL}/{fname}"
        print(f"[DOWNLOAD] {url} -> {target}")
        urllib.request.urlretrieve(url, target)
        print(f"[DONE] {fname} ({target.stat().st_size / 1e6:.2f} MB)")
        downloaded.append(target)
    return downloaded


def load_csv_files(
    file_names: Iterable[str],
    data_dir: Path = RAW_DATA_DIR,
    add_source_col: bool = True,
) -> pd.DataFrame:
    """Read and concatenate one or more HAI CSV/CSV.GZ files in order."""
    frames: list[pd.DataFrame] = []
    for fname in file_names:
        path = data_dir / fname
        if not path.exists():
            raise FileNotFoundError(
                f"Dataset file not found: {path}. Run data_loader first to download HAI-21.03."
            )
        df = pd.read_csv(path)
        if add_source_col:
            df["source_file"] = fname
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    download_hai_files()
