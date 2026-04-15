
import numpy as np
import pandas as pd

def prepare_latest_player_snapshot(df, fatigue_bundle, performance_bundle):
    latest = (
        df.sort_values("match_date")
          .groupby(["player_id", "player_name", "team", "position"], as_index=False)
          .tail(1)
          .copy()
    )
    for c in fatigue_bundle["features"]:
        latest[c] = latest[c].fillna(latest[c].median())
    for c in performance_bundle["features"]:
        latest[c] = latest[c].fillna(latest[c].median())

    latest["fatigue_probability"] = fatigue_bundle["model"].predict_proba(
        latest[fatigue_bundle["features"]]
    )[:, 1]
    latest["expected_next_performance"] = performance_bundle["model"].predict(
        latest[performance_bundle["features"]]
    )
    latest["fatigue_label"] = np.where(
        latest["fatigue_probability"] >= 0.60, "Alto",
        np.where(latest["fatigue_probability"] >= 0.40, "Medio", "Bajo")
    )
    return latest.sort_values(["team", "expected_next_performance"], ascending=[True, False])

def recommendation_from_row(row):
    if row["fatigue_probability"] >= 0.60:
        return "Reducir carga competitiva y priorizar recuperación."
    if row["fatigue_probability"] >= 0.40:
        return "Mantener control de minutos y revisar bienestar previo al partido."
    return "Jugador apto para carga normal según el modelo."
