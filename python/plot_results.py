"""Generate report figures from downloaded real ECG/noise and denoising outputs."""

from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pywt

from project_config import FIGURES_DIR, PROCESSED_DIR, WAVELET, WAVELET_LEVEL


plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def load_manifest() -> dict:
    return json.loads((PROCESSED_DIR / "manifest.json").read_text(encoding="utf-8"))


def plot_noise_examples(manifest: dict) -> None:
    fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=False)
    for ax, noise in zip(axes, manifest["nstdb_noise_records"]):
        df = pd.read_csv(PROCESSED_DIR / noise["csv"])
        view = df.iloc[: int(noise["fs_hz"] * 8)]
        ax.plot(view["time_s"], view["noise_mv"], linewidth=0.8)
        ax.set_title(f"NSTDB real noise: {noise['noise_id']} ({noise['label']})")
        ax.set_ylabel("mV")
        ax.grid(alpha=0.25)
    axes[-1].set_xlabel("Time (s)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "real_noise_examples.png", dpi=220)
    plt.close(fig)


def plot_12lead_overview(manifest: dict) -> None:
    record = manifest["ptbxl_records"][0]
    df = pd.read_csv(PROCESSED_DIR / record["csv"])
    leads = record["lead_names"]
    fig, axes = plt.subplots(6, 2, figsize=(12, 10), sharex=True)
    axes = axes.ravel()
    for ax, lead in zip(axes, leads):
        ax.plot(df["time_s"], df[lead], linewidth=0.75)
        ax.set_title(lead, loc="left", fontsize=10)
        ax.grid(alpha=0.2)
    axes[-1].set_xlabel("Time (s)")
    axes[-2].set_xlabel("Time (s)")
    fig.suptitle(f"PTB-XL real 12-lead ECG overview, record {record['ecg_id']}", y=0.995)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ptbxl_12lead_overview.png", dpi=220)
    plt.close(fig)


def plot_10_record_grid(manifest: dict) -> None:
    fig, axes = plt.subplots(5, 2, figsize=(12, 10), sharex=True)
    axes = axes.ravel()
    for ax, record in zip(axes, manifest["ptbxl_records"]):
        df = pd.read_csv(PROCESSED_DIR / record["csv"])
        lead = "II" if "II" in df.columns else record["lead_names"][0]
        ax.plot(df["time_s"], df[lead], linewidth=0.75)
        ax.set_title(f"PTB-XL {record['ecg_id']} Lead {lead}", loc="left", fontsize=10)
        ax.grid(alpha=0.2)
    fig.suptitle("10 real PTB-XL ECG records used in this report", y=0.995)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ten_ptbxl_records_leadII.png", dpi=220)
    plt.close(fig)


def plot_denoising_example() -> None:
    df = pd.read_csv(PROCESSED_DIR / "exports" / "example_12lead_for_matlab.csv")
    lead = "II"
    time = df["time_s"]
    clean = df[f"clean_{lead}"]
    noisy = df[f"noisy_{lead}"]
    denoised = df[f"denoised_{lead}"]

    fig, axes = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
    axes[0].plot(time, clean, linewidth=0.9)
    axes[0].set_title("Original real PTB-XL ECG")
    axes[1].plot(time, noisy, linewidth=0.9, color="#b65f00")
    axes[1].set_title("ECG after adding real NSTDB noise")
    axes[2].plot(time, denoised, linewidth=0.9, color="#1b7f5a")
    axes[2].set_title("Wavelet denoised ECG")
    for ax in axes:
        ax.set_ylabel("mV")
        ax.grid(alpha=0.25)
    axes[-1].set_xlabel("Time (s)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "leadII_denoising_comparison.png", dpi=220)
    plt.close(fig)


def plot_wavelet_coefficients() -> None:
    df = pd.read_csv(PROCESSED_DIR / "exports" / "example_12lead_for_matlab.csv")
    x = np.array(df["noisy_II"].to_numpy(dtype=float), copy=True)
    level = min(WAVELET_LEVEL, pywt.dwt_max_level(len(x), pywt.Wavelet(WAVELET).dec_len))
    coeffs = pywt.wavedec(x, WAVELET, mode="symmetric", level=level)
    fig, axes = plt.subplots(len(coeffs), 1, figsize=(10, 9))
    labels = [f"A{level}"] + [f"D{i}" for i in range(level, 0, -1)]
    for ax, coeff, label in zip(axes, coeffs, labels):
        ax.plot(coeff, linewidth=0.75)
        ax.set_ylabel(label)
        ax.grid(alpha=0.2)
    axes[0].set_title(f"Wavelet decomposition coefficients ({WAVELET}, level {WAVELET_LEVEL})")
    axes[-1].set_xlabel("Coefficient index")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "wavelet_decomposition_coefficients.png", dpi=220)
    plt.close(fig)


def plot_metrics() -> None:
    metrics = pd.read_csv(PROCESSED_DIR / "metrics.csv")
    lead_summary = metrics.groupby("lead", sort=False)[["input_snr_db", "output_snr_db", "rmse_noisy", "rmse_denoised"]].mean()

    fig, ax = plt.subplots(figsize=(12, 5))
    x = np.arange(len(lead_summary))
    width = 0.36
    ax.bar(x - width / 2, lead_summary["input_snr_db"], width, label="Before denoising")
    ax.bar(x + width / 2, lead_summary["output_snr_db"], width, label="After denoising")
    ax.set_xticks(x)
    ax.set_xticklabels(lead_summary.index)
    ax.set_ylabel("SNR (dB)")
    ax.set_title("Average SNR across 10 real PTB-XL records by lead")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "snr_by_lead.png", dpi=220)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(x - width / 2, lead_summary["rmse_noisy"], width, label="Noisy")
    ax.bar(x + width / 2, lead_summary["rmse_denoised"], width, label="Denoised")
    ax.set_xticks(x)
    ax.set_xticklabels(lead_summary.index)
    ax.set_ylabel("RMSE")
    ax.set_title("Average RMSE across 10 real PTB-XL records by lead")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "rmse_by_lead.png", dpi=220)
    plt.close(fig)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest()
    plot_noise_examples(manifest)
    plot_12lead_overview(manifest)
    plot_10_record_grid(manifest)
    plot_denoising_example()
    plot_wavelet_coefficients()
    plot_metrics()
    print(f"Wrote figures to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
