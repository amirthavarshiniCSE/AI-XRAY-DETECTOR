"""A tiny FAKE dataset in NIH's layout, only to prove the code runs. Scores on it mean nothing."""
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from config import LABELS


def make_dataset(root: Path, patients: int = 20, per_patient: int = 3) -> Path:
    rng = np.random.default_rng(0)
    folder = root / "images_001" / "images"
    folder.mkdir(parents=True)
    rows = []
    for patient in range(1, patients + 1):
        for visit in range(per_patient):
            name = f"{patient:08d}_{visit:03d}.png"
            index = patient * per_patient + visit
            found = [LABELS[index % len(LABELS)], LABELS[(index // 2) % len(LABELS)]]
            text = "No Finding" if index % 4 == 0 else "|".join(dict.fromkeys(found))
            yy, xx = np.mgrid[0:256, 0:256]
            image = 40 + 120 * np.exp(-((xx - 128) ** 2 + (yy - 128) ** 2) / 9000) + rng.normal(0, 12, (256, 256))
            cv2.imwrite(str(folder / name), np.clip(image, 0, 255).astype(np.uint8))
            rows.append({"Image Index": name, "Finding Labels": text, "Patient ID": patient})
    pd.DataFrame(rows).to_csv(root / "Data_Entry_2017.csv", index=False)
    return root
