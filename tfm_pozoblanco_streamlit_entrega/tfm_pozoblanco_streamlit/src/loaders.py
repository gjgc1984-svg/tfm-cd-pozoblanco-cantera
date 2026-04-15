
from pathlib import Path
import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parents[1]

def load_raw_data():
    raw = ROOT / "data" / "raw"
    return {
        "players": pd.read_csv(raw / "players.csv"),
        "matches": pd.read_csv(raw / "matches.csv"),
        "gps": pd.read_csv(raw / "gps_sessions.csv"),
        "load": pd.read_csv(raw / "training_load.csv"),
        "injuries": pd.read_csv(raw / "injuries.csv"),
    }

def load_processed_data():
    path = ROOT / "data" / "processed" / "player_match_features.csv"
    df = pd.read_csv(path)
    df["match_date"] = pd.to_datetime(df["match_date"])
    return df

def load_models():
    models = ROOT / "models"
    performance = joblib.load(models / "player_performance_model.joblib")
    fatigue = joblib.load(models / "fatigue_risk_classifier.joblib")
    return performance, fatigue
