# Data Policy

The repository does not bundle PTB-XL or MIT-BIH Noise Stress Test Database files.

Run:

```bash
python python/download_data.py
```

The script downloads a compact reproducible subset:

- 10 real 12-lead ECG records from PTB-XL v1.0.3.
- Real baseline wander (`bw`), muscle artifact (`ma`), and electrode motion artifact (`em`) noise from the MIT-BIH Noise Stress Test Database v1.0.0.

Noise is only resampled and amplitude-scaled during experiments to match the ECG length and target SNR. No Gaussian, sinusoidal, or synthetic noise is generated.
