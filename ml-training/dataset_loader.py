"""Reads the NIH ChestX-ray14 metadata and splits it BY PATIENT.

Why by patient? One patient often has several X-rays. If some land in training and others in
testing, the model can recognise the person instead of the disease and the test score is inflated.

Check a download:   python dataset_loader.py --data-dir /content/nih
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from config import LABELS, NO_FINDING, SEED

CSV_NAMES = ("Data_Entry_2017.csv", "Data_Entry_2017_v2020.csv", "sample_labels.csv")


def find_metadata(data_dir: Path) -> Path:
    for name in CSV_NAMES:
        matches = sorted(data_dir.rglob(name))
        if matches:
            return matches[0]
    raise FileNotFoundError(f"No label file ({', '.join(CSV_NAMES)}) found under {data_dir}")


def index_images(data_dir: Path) -> dict[str, str]:
    """Maps file name -> path. Works however the images_001 ... images_012 folders are arranged."""
    return {p.name: str(p) for p in data_dir.rglob("*.png")}


def load_metadata(data_dir, csv_path=None) -> pd.DataFrame:
    """One row per image with columns: image, path, patient_id and one 0/1 column per label."""
    data_dir = Path(data_dir)
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Data directory does not exist: {data_dir}")
    table = pd.read_csv(csv_path or find_metadata(data_dir))
    missing = {"Image Index", "Finding Labels", "Patient ID"} - set(table.columns)
    if missing:
        raise ValueError(f"Label file is missing columns: {sorted(missing)}")

    findings = table["Finding Labels"].str.split("|")
    unknown = set(findings.explode()) - set(LABELS) - {NO_FINDING}
    if unknown:
        raise ValueError(f"Unknown labels in the CSV: {sorted(unknown)}")

    images = index_images(data_dir)
    frame = pd.DataFrame({
        "image": table["Image Index"],
        "path": table["Image Index"].map(images),
        "patient_id": table["Patient ID"],
    })
    for label in LABELS:
        frame[label] = findings.apply(lambda found, name=label: int(name in found))

    absent = int(frame["path"].isna().sum())
    if absent:
        print(f"WARNING: {absent} of {len(frame)} images listed in the CSV were not found; skipping them.")
    frame = frame.dropna(subset=["path"]).reset_index(drop=True)
    if frame.empty:
        raise FileNotFoundError(f"None of the listed images were found under {data_dir}")
    return frame


def _split_patients(patients: np.ndarray, fraction: float, rng) -> set:
    shuffled = rng.permutation(patients)
    return set(shuffled[:max(1, round(len(shuffled) * fraction))])


def patient_split(frame: pd.DataFrame, val_fraction=0.1, test_fraction=0.2, test_list=None, seed=SEED):
    """Returns (train, validation, test) with no patient in more than one part.

    If NIH's official test_list.txt is given, it defines the test set, which makes your results
    comparable with published work. Otherwise patients are split at random with a fixed seed.
    """
    rng = np.random.default_rng(seed)
    patients = np.sort(frame["patient_id"].unique())
    if len(patients) < 3:
        raise ValueError("At least 3 different patients are needed to split the data.")
    if test_list:
        names = set(Path(test_list).read_text().split())
        test_patients = set(frame.loc[frame["image"].isin(names), "patient_id"])
        if not test_patients:
            raise ValueError("No image in the test list matches the dataset.")
    else:
        test_patients = _split_patients(patients, test_fraction, rng)
    remaining = np.array([p for p in patients if p not in test_patients])
    # val_fraction is a share of ALL patients, so rescale it to the remaining ones.
    share = min(0.5, val_fraction * len(patients) / max(1, len(remaining)))
    val_patients = _split_patients(remaining, share, rng)

    test = frame[frame["patient_id"].isin(test_patients)]
    val = frame[frame["patient_id"].isin(val_patients)]
    train = frame[~frame["patient_id"].isin(test_patients | val_patients)]
    parts = (train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True))
    assert_no_leakage(*parts)
    return parts


def assert_no_leakage(*parts) -> None:
    seen: set = set()
    for part in parts:
        if part.empty:
            raise ValueError("A split is empty; use more data or different fractions.")
        patients = set(part["patient_id"])
        if seen & patients:
            raise ValueError("Data leakage: a patient appears in more than one split.")
        seen |= patients


def describe(parts: dict) -> pd.DataFrame:
    """Positive counts per label and split."""
    table = pd.DataFrame({name: part[LABELS].sum() for name, part in parts.items()})
    table.loc["(no finding)"] = {n: int((p[LABELS].sum(axis=1) == 0).sum()) for n, p in parts.items()}
    table.loc["(images)"] = {n: len(p) for n, p in parts.items()}
    table.loc["(patients)"] = {n: p["patient_id"].nunique() for n, p in parts.items()}
    return table.astype(int)


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect the dataset and its patient-level split.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--test-list")
    args = parser.parse_args()
    train, val, test = patient_split(load_metadata(args.data_dir), test_list=args.test_list)
    print(describe({"train": train, "validation": val, "test": test}).to_string())


if __name__ == "__main__":
    main()
