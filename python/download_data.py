"""Download a compact real-data subset for the ECG wavelet denoising report.

Data sources:
- PTB-XL v1.0.3: real clinical 12-lead ECG records.
- MIT-BIH Noise Stress Test Database v1.0.0: real ambulatory ECG noise.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import wfdb

from project_config import (
    LEAD_NAMES,
    NOISE_RECORDS,
    NSTDB_VERSION,
    PROCESSED_DIR,
    PTBXL_METADATA_URL,
    PTBXL_VERSION,
    SELECTED_RECORD_COUNT,
)


def ensure_dirs() -> None:
    (PROCESSED_DIR / "ptbxl").mkdir(parents=True, exist_ok=True)
    (PROCESSED_DIR / "nstdb").mkdir(parents=True, exist_ok=True)


def save_ptbxl_records() -> list[dict]:
    metadata = pd.read_csv(PTBXL_METADATA_URL)
    selected = metadata.sort_values("ecg_id").head(SELECTED_RECORD_COUNT)
    records: list[dict] = []

    for _, row in selected.iterrows():
        ecg_id = int(row["ecg_id"])
        record_path = str(row["filename_lr"])
        record_parent = str(Path(record_path).parent)
        record_name = Path(record_path).name
        print(f"Downloading PTB-XL ECG {ecg_id}: {record_path}")
        record = wfdb.rdrecord(record_name, pn_dir=f"{PTBXL_VERSION}/{record_parent}")
        signals = np.asarray(record.p_signal, dtype=float)
        fs = float(record.fs)
        names = list(record.sig_name) if record.sig_name else LEAD_NAMES
        seconds = np.arange(signals.shape[0]) / fs

        out = pd.DataFrame(signals, columns=names)
        out.insert(0, "time_s", seconds)
        csv_path = PROCESSED_DIR / "ptbxl" / f"ptbxl_{ecg_id:05d}.csv"
        out.to_csv(csv_path, index=False)

        records.append(
            {
                "ecg_id": ecg_id,
                "source_record": record_path,
                "csv": str(csv_path.relative_to(PROCESSED_DIR)),
                "fs_hz": fs,
                "lead_names": names,
                "samples": int(signals.shape[0]),
                "scp_codes": row.get("scp_codes", ""),
            }
        )

    return records


def save_noise_records() -> list[dict]:
    records: list[dict] = []
    for noise_id, label in NOISE_RECORDS.items():
        print(f"Downloading NSTDB real noise {noise_id}: {label}")
        record = wfdb.rdrecord(noise_id, pn_dir=NSTDB_VERSION, sampto=360 * 120)
        signal = np.asarray(record.p_signal[:, 0], dtype=float)
        fs = float(record.fs)
        seconds = np.arange(signal.size) / fs

        out = pd.DataFrame({"time_s": seconds, "noise_mv": signal})
        csv_path = PROCESSED_DIR / "nstdb" / f"noise_{noise_id}.csv"
        out.to_csv(csv_path, index=False)

        records.append(
            {
                "noise_id": noise_id,
                "label": label,
                "source_record": noise_id,
                "csv": str(csv_path.relative_to(PROCESSED_DIR)),
                "fs_hz": fs,
                "samples": int(signal.size),
            }
        )

    return records


def main() -> None:
    ensure_dirs()
    ptbxl = save_ptbxl_records()
    nstdb = save_noise_records()
    manifest = {
        "ptbxl_version": PTBXL_VERSION,
        "nstdb_version": NSTDB_VERSION,
        "ptbxl_records": ptbxl,
        "nstdb_noise_records": nstdb,
        "note": "ECG and noise are both real public PhysioNet data. Noise is not synthesized.",
    }
    manifest_path = PROCESSED_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {manifest_path}")


if __name__ == "__main__":
    main()
