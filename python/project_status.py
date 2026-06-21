"""Print a compact status report for the ECG denoising project."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from project_config import FIGURES_DIR, PROCESSED_DIR, REPORT_DIR, ROOT


EXPECTED_FIGURES = [
    "real_noise_examples.png",
    "ptbxl_12lead_overview.png",
    "ten_ptbxl_records_leadII.png",
    "leadII_denoising_comparison.png",
    "wavelet_decomposition_coefficients.png",
    "snr_by_lead.png",
    "rmse_by_lead.png",
]


def mark(ok: bool) -> str:
    return "OK" if ok else "MISSING"


def relative(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def check_manifest() -> None:
    manifest_path = PROCESSED_DIR / "manifest.json"
    print(f"[{mark(manifest_path.exists())}] {relative(manifest_path)}")
    if not manifest_path.exists():
        return

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ptbxl = manifest.get("ptbxl_records", [])
    noise = manifest.get("nstdb_noise_records", [])
    print(f"  PTB-XL records: {len(ptbxl)}")
    print(f"  NSTDB noise records: {len(noise)}")
    print(f"  Data note: {manifest.get('note', 'n/a')}")


def check_metrics() -> None:
    metrics_path = PROCESSED_DIR / "metrics.csv"
    print(f"[{mark(metrics_path.exists())}] {relative(metrics_path)}")
    if not metrics_path.exists():
        return

    metrics = pd.read_csv(metrics_path)
    record_count = metrics["ecg_id"].nunique() if "ecg_id" in metrics else 0
    lead_count = metrics["lead"].nunique() if "lead" in metrics else 0
    print(f"  Rows: {len(metrics)}")
    print(f"  Records x leads: {record_count} x {lead_count}")

    cols = ["input_snr_db", "output_snr_db", "snr_improvement_db", "rmse_noisy", "rmse_denoised"]
    if all(col in metrics.columns for col in cols):
        summary = metrics[cols].mean()
        print("  Metric means:")
        for key, value in summary.items():
            print(f"    {key}: {value:.4f}")
        improved = int((metrics["snr_improvement_db"] > 0).sum())
        print(f"  Positive SNR improvements: {improved}/{len(metrics)}")


def check_figures() -> None:
    print(f"[{mark(FIGURES_DIR.exists())}] {relative(FIGURES_DIR)}")
    for name in EXPECTED_FIGURES:
        path = FIGURES_DIR / name
        detail = f"{path.stat().st_size / 1024:.1f} KiB" if path.exists() else ""
        print(f"  [{mark(path.exists())}] {name} {detail}".rstrip())


def check_report() -> None:
    print(f"[{mark(REPORT_DIR.exists())}] {relative(REPORT_DIR)}")
    if not REPORT_DIR.exists():
        return

    report_files = sorted(path for path in REPORT_DIR.iterdir() if path.is_file())
    if not report_files:
        print("  No report files yet.")
        return

    for path in report_files:
        print(f"  {path.name} ({path.stat().st_size / 1024:.1f} KiB)")


def main() -> None:
    print(f"Project: {ROOT}")
    check_manifest()
    check_metrics()
    check_figures()
    check_report()


if __name__ == "__main__":
    main()
