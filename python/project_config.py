from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
FIGURES_DIR = ROOT / "figures"
REPORT_DIR = ROOT / "report"

PTBXL_VERSION = "ptb-xl/1.0.3"
NSTDB_VERSION = "nstdb/1.0.0"

PTBXL_METADATA_URL = "https://physionet.org/files/ptb-xl/1.0.3/ptbxl_database.csv"
SELECTED_RECORD_COUNT = 10
NOISE_RECORDS = {
    "bw": "baseline wander",
    "ma": "muscle artifact",
    "em": "electrode motion artifact",
}

LEAD_NAMES = ["I", "II", "III", "AVR", "AVL", "AVF", "V1", "V2", "V3", "V4", "V5", "V6"]
TARGET_SNR_DB = 0.0
WAVELET = "db6"
WAVELET_LEVEL = 6
THRESHOLD_SCALE = 0.2
