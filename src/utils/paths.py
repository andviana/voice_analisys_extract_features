from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_AUDIOS_DIR = DATA_DIR / "raw_audios"
META_DIR = DATA_DIR / "metadata"
PROCESSED_DIR = DATA_DIR / "processed"

P_CACHE_DIR = PROCESSED_DIR / "p_cache"
Q_FOLDS_DIR = PROCESSED_DIR / "q_search_folds"
FEATURES_DIR = PROCESSED_DIR / "features"

TARGET_SR = 44100
TARGET_DB = -1.0


# --- CRITÉRIOS DE INCLUSÃO - validação ---
INCL_DUR_MIN = 1.5           
INCL_SNR_MIN = 2.0           
INCL_CLIPPING_MAX = 0.20  