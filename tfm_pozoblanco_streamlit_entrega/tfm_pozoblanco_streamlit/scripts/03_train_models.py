
from pathlib import Path
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score, f1_score, roc_auc_score

BASE = Path(__file__).resolve().parents[1]
MODELS = BASE / "models"
MODELS.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(BASE / "data" / "processed" / "player_match_features.csv")

# Modelo de rendimiento esperado
perf_cols = [
    "age","position_code","home_game","availability_code","minutes","distance_km","sprints",
    "training_load","rpe","risk_fatigue","shots","key_passes","pass_pct","duel_win_pct",
    "prev3_minutes","prev3_distance_km","prev3_sprints","prev3_training_load","prev3_rpe",
    "prev3_risk_fatigue","prev3_shots","prev3_key_passes","prev3_pass_pct","prev3_duel_win_pct",
    "prev3_performance_score","prev5_goals","prev5_assists","team_avg_perf","is_juvenil"
]
perf_df = df.dropna(subset=["target_next_performance"]).copy()
for c in perf_cols:
    perf_df[c] = perf_df[c].fillna(perf_df[c].median())

X = perf_df[perf_cols]
y = perf_df["target_next_performance"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
perf_model = RandomForestRegressor(n_estimators=250, random_state=42, max_depth=8, min_samples_leaf=2)
perf_model.fit(X_train, y_train)
pred = perf_model.predict(X_test)
perf_metrics = {
    "mae": float(mean_absolute_error(y_test, pred)),
    "r2": float(r2_score(y_test, pred))
}
joblib.dump({"model": perf_model, "features": perf_cols, "metrics": perf_metrics}, MODELS / "player_performance_model.joblib")

# Clasificador de fatiga
fatigue_cols = [
    "age","position_code","minutes","distance_km","sprints","training_load","rpe","risk_fatigue",
    "prev3_minutes","prev3_distance_km","prev3_sprints","prev3_training_load","prev3_rpe",
    "prev3_risk_fatigue","prev3_performance_score","prev5_goals","prev5_assists","team_avg_perf"
]
fatigue_df = df.dropna(subset=["target_next_high_fatigue"]).copy()
for c in fatigue_cols:
    fatigue_df[c] = fatigue_df[c].fillna(fatigue_df[c].median())

X = fatigue_df[fatigue_cols]
y = fatigue_df["target_next_high_fatigue"].astype(int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
fatigue_model = RandomForestClassifier(n_estimators=250, random_state=42, max_depth=8, min_samples_leaf=2)
fatigue_model.fit(X_train, y_train)
proba = fatigue_model.predict_proba(X_test)[:, 1]
pred = (proba >= 0.5).astype(int)
fatigue_metrics = {
    "accuracy": float(accuracy_score(y_test, pred)),
    "f1": float(f1_score(y_test, pred)),
    "auc": float(roc_auc_score(y_test, proba))
}
joblib.dump({"model": fatigue_model, "features": fatigue_cols, "metrics": fatigue_metrics}, MODELS / "fatigue_risk_classifier.joblib")

print("Modelos guardados en /models")
