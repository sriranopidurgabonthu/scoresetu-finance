from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "scoresetu.db"
MODEL_PATH = DATA_DIR / "credit_model.joblib"

MODEL_VERSION = "v1.0.0-synthetic"
SCORE_MIN = 300
SCORE_MAX = 900
LOW_BALANCE_THRESHOLD = 500.0
