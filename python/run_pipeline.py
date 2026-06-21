"""Run the reproducible ECG denoising report pipeline."""

from __future__ import annotations

import subprocess
import sys

from project_config import PROCESSED_DIR, ROOT


def run(args: list[str]) -> None:
    print(f"\n$ {' '.join(args)}")
    subprocess.run(args, cwd=ROOT, check=True)


def main() -> None:
    python = sys.executable
    if not (PROCESSED_DIR / "manifest.json").exists():
        run([python, "python/download_data.py"])
    else:
        print("Using existing data/processed/manifest.json")

    run([python, "python/wavelet_denoise.py"])
    run([python, "python/plot_results.py"])
    run([python, "python/generate_report.py"])
    run([python, "python/project_status.py"])


if __name__ == "__main__":
    main()
