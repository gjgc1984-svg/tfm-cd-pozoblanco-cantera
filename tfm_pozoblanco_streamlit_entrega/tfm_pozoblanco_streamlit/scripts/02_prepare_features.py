
from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW / "player_matches.csv")
df["match_date"] = pd.to_datetime(df["match_date"])
df = df.sort_values(["player_id", "match_date"]).reset_index(drop=True)

for col in ["minutes","distance_km","sprints","training_load","rpe","risk_fatigue","shots","key_passes","pass_pct","duel_win_pct","performance_score"]:
    df[f"prev3_{col}"] = df.groupby("player_id")[col].transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
for col in ["goals","assists"]:
    df[f"prev5_{col}"] = df.groupby("player_id")[col].transform(lambda s: s.shift(1).rolling(5, min_periods=1).sum())

team_res = df.groupby(["team","match_id"])["performance_score"].mean().rename("team_avg_perf").reset_index()
df = df.merge(team_res, on=["team","match_id"], how="left")
df["home_game"] = (df["home_away"] == "Casa").astype(int)
df["is_juvenil"] = (df["team"] == "Juvenil").astype(int)
df["position_code"] = df["position"].map({"POR":0,"DEF":1,"MED":2,"EXT":3,"DEL":4})
df["availability_code"] = df["availability"].map({"Titular":2,"Suplente":1,"No convocado":0})
df["target_next_performance"] = df.groupby("player_id")["performance_score"].shift(-1)
df["target_next_high_fatigue"] = (df.groupby("player_id")["risk_fatigue"].shift(-1) >= 0.45).astype(float)

df.to_csv(PROCESSED / "player_match_features.csv", index=False, encoding="utf-8-sig")
print("Dataset procesado guardado en data/processed/player_match_features.csv")
