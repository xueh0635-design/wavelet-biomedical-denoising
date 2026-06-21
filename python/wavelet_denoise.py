"""Wavelet denoising experiment using real PTB-XL ECG and real NSTDB noise."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pywt
from scipy import signal

from project_config import (
    FIGURES_DIR,
    LEAD_NAMES,
    PROCESSED_DIR,
    TARGET_SNR_DB,
    THRESHOLD_SCALE,
    WAVELET,
    WAVELET_LEVEL,
)


def snr_db(clean: np.ndarray, test: np.ndarray) -> float:
    noise = test - clean
    return float(10 * np.log10(np.sum(clean**2) / (np.sum(noise**2) + 1e-12)))


def rmse(clean: np.ndarray, test: np.ndarray) -> float:
    return float(np.sqrt(np.mean((clean - test) ** 2)))


def corrcoef(clean: np.ndarray, test: np.ndarray) -> float:
    if np.std(clean) < 1e-12 or np.std(test) < 1e-12:
        return 0.0
    return float(np.corrcoef(clean, test)[0, 1])


def resample_noise(noise: np.ndarray, target_len: int) -> np.ndarray:
    if noise.size < 2:
        raise ValueError("Noise vector is too short.")
    if noise.size == target_len:
        return noise.copy()
    return signal.resample(noise, target_len)


def scale_noise_to_snr(clean: np.ndarray, noise: np.ndarray, target_snr_db: float) -> np.ndarray:
    clean_power = np.mean(clean**2)
    noise_power = np.mean(noise**2) + 1e-12
    target_noise_power = clean_power / (10 ** (target_snr_db / 10))
    return noise * np.sqrt(target_noise_power / noise_power)


def wavelet_denoise(
    x: np.ndarray,
    wavelet: str = WAVELET,
    level: int = WAVELET_LEVEL,
    threshold_scale: float = THRESHOLD_SCALE,
) -> np.ndarray:
    max_level = pywt.dwt_max_level(len(x), pywt.Wavelet(wavelet).dec_len)
    level = min(level, max_level)
    coeffs = pywt.wavedec(x, wavelet, mode="symmetric", level=level)
    sigma = np.median(np.abs(coeffs[-1] - np.median(coeffs[-1]))) / 0.6745
    denoised_coeffs = [coeffs[0]]
    for detail_index, detail in enumerate(coeffs[1:], start=1):
        # Stronger shrinkage is applied to the finest details, where NSTDB muscle
        # and electrode artifacts are most visible. Coarser details are preserved
        # to protect QRS morphology and low-frequency ECG content.
        fine_detail_start = max(1, len(coeffs) - 3)
        band_scale = threshold_scale if detail_index >= fine_detail_start else threshold_scale * 0.3
        threshold = band_scale * sigma * np.sqrt(2 * np.log(len(x)))
        denoised_coeffs.append(pywt.threshold(detail, threshold, mode="soft"))
    y = pywt.waverec(denoised_coeffs, wavelet, mode="symmetric")
    return y[: len(x)]


def build_real_noise_mix(noise_bank: dict[str, np.ndarray], target_len: int, lead_index: int) -> np.ndarray:
    """Mix real NSTDB bw, ma, and em noise with deterministic offsets."""
    pieces = []
    for noise_offset, noise_id in enumerate(["bw", "ma", "em"]):
        raw = noise_bank[noise_id]
        shift = (lead_index * 200 + noise_offset * 500) % raw.size
        shifted = np.roll(raw, shift)
        resampled = resample_noise(shifted, target_len)
        normalized = (resampled - np.mean(resampled)) / (np.std(resampled) + 1e-12)
        pieces.append(normalized)
    return np.mean(np.vstack(pieces), axis=0)


def load_manifest() -> dict:
    manifest_path = PROCESSED_DIR / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError("Run python/download_data.py before wavelet_denoise.py")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def load_noise_bank(manifest: dict) -> dict[str, np.ndarray]:
    bank = {}
    for record in manifest["nstdb_noise_records"]:
        path = PROCESSED_DIR / record["csv"]
        bank[record["noise_id"]] = pd.read_csv(path)["noise_mv"].to_numpy(dtype=float)
    return bank


def process() -> pd.DataFrame:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    (PROCESSED_DIR / "exports").mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    noise_bank = load_noise_bank(manifest)
    rows = []
    first_export_done = False

    for record_info in manifest["ptbxl_records"]:
        ecg_path = PROCESSED_DIR / record_info["csv"]
        ecg = pd.read_csv(ecg_path)
        fs = float(record_info["fs_hz"])
        time_s = ecg["time_s"].to_numpy(dtype=float)
        lead_names = [name for name in record_info["lead_names"] if name in ecg.columns]

        noisy_df = pd.DataFrame({"time_s": time_s})
        denoised_df = pd.DataFrame({"time_s": time_s})
        clean_df = pd.DataFrame({"time_s": time_s})

        for lead_idx, lead in enumerate(lead_names):
            clean = ecg[lead].to_numpy(dtype=float)
            real_noise = build_real_noise_mix(noise_bank, clean.size, lead_idx)
            scaled_noise = scale_noise_to_snr(clean, real_noise, TARGET_SNR_DB)
            noisy = clean + scaled_noise
            denoised = wavelet_denoise(noisy)

            clean_df[lead] = clean
            noisy_df[lead] = noisy
            denoised_df[lead] = denoised
            rows.append(
                {
                    "ecg_id": record_info["ecg_id"],
                    "lead": lead,
                    "noise_source": "NSTDB bw+ma+em",
                    "input_snr_db": snr_db(clean, noisy),
                    "output_snr_db": snr_db(clean, denoised),
                    "snr_improvement_db": snr_db(clean, denoised) - snr_db(clean, noisy),
                    "rmse_noisy": rmse(clean, noisy),
                    "rmse_denoised": rmse(clean, denoised),
                    "corr_noisy": corrcoef(clean, noisy),
                    "corr_denoised": corrcoef(clean, denoised),
                }
            )

        if not first_export_done:
            export = clean_df.add_prefix("clean_")
            export.insert(0, "time_s", time_s)
            for lead in lead_names:
                export[f"noisy_{lead}"] = noisy_df[lead]
                export[f"denoised_{lead}"] = denoised_df[lead]
            export.to_csv(PROCESSED_DIR / "exports" / "example_12lead_for_matlab.csv", index=False)
            first_export_done = True

        noisy_df.to_csv(PROCESSED_DIR / "exports" / f"noisy_{record_info['ecg_id']:05d}.csv", index=False)
        denoised_df.to_csv(PROCESSED_DIR / "exports" / f"denoised_{record_info['ecg_id']:05d}.csv", index=False)

    metrics = pd.DataFrame(rows)
    metrics.to_csv(PROCESSED_DIR / "metrics.csv", index=False)
    print(metrics.groupby("lead")[["snr_improvement_db", "rmse_noisy", "rmse_denoised", "corr_denoised"]].mean())
    print(f"Wrote metrics to {PROCESSED_DIR / 'metrics.csv'}")
    return metrics


if __name__ == "__main__":
    process()
