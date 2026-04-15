
from pathlib import Path
import pandas as pd
import numpy as np
import random

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

random.seed(42)
np.random.seed(42)

teams = [
    ("Juvenil", 2007, 2008, 22),
    ("Cadete A", 2009, 2010, 20),
    ("Cadete B", 2010, 2011, 20),
    ("Infantil A", 2011, 2012, 18),
    ("Infantil B", 2012, 2013, 18),
]
positions = ["POR","DEF","DEF","DEF","MED","MED","MED","EXT","DEL"]
first_names = ["Alejandro","Pablo","Álvaro","Javier","Diego","Manuel","Hugo","Daniel","Sergio","Adrián","Mario","Antonio","Francisco","Juan","Raúl","David","Rubén","Jesús","Carlos","Iván","Miguel","Nicolás","Samuel","Andrés","Ismael","Marcos","Ángel","Lucas","Pedro","José"]
last_names = ["García","López","Fernández","Ruiz","Gómez","Sánchez","Romero","Torres","Jiménez","Moreno","Navarro","Muñoz","Castro","Vázquez","Molina","Ortega","Herrera","Gil","Ramos","Cabrera","Domínguez","Reyes","León","Calero","Bravo","Serrano","Vega","Campos"]

players = []
pid = 1
for team, by_start, by_end, n in teams:
    for _ in range(n):
        birth_year = random.choice(range(by_start, by_end + 1))
        players.append({
            "player_id": pid,
            "player_name": f"{random.choice(first_names)} {random.choice(last_names)} {random.choice(last_names)}",
            "team": team,
            "position": random.choice(positions),
            "birth_year": birth_year,
            "age": 2026 - birth_year,
            "dominant_foot": random.choice(["Derecha","Derecha","Izquierda"]),
        })
        pid += 1

players_df = pd.DataFrame(players)
players_df.to_csv(RAW / "players.csv", index=False, encoding="utf-8-sig")

team_jornadas = {"Juvenil": 26, "Cadete A": 24, "Cadete B": 24, "Infantil A": 22, "Infantil B": 22}
team_strength = {"Juvenil": 1.02, "Cadete A": 1.00, "Cadete B": 0.95, "Infantil A": 1.03, "Infantil B": 0.97}
opponents = ["Pozoblanco B","Apademar","Peñarroya","Hinojosa","Montoro","Priego","Cabra","Lucena","Don Bosco","Montalbeño","Palma del Río","Bujalance","Villanueva","Belalcázar","Baena"]
start_dates = {"Juvenil":"2025-09-07", "Cadete A":"2025-09-14","Cadete B":"2025-09-14","Infantil A":"2025-09-21","Infantil B":"2025-09-21"}

matches = []
match_id = 1
for team, jornadas in team_jornadas.items():
    dates = pd.date_range(start_dates[team], periods=jornadas, freq="7D")
    for jornada, date in enumerate(dates, start=1):
        gf = max(0, int(np.random.normal(1.7 * team_strength[team], 1.0)))
        gc = max(0, int(np.random.normal(1.2 / team_strength[team], 0.9)))
        result = "Victoria" if gf > gc else ("Empate" if gf == gc else "Derrota")
        matches.append({
            "match_id": match_id,
            "team": team,
            "jornada": jornada,
            "match_date": date.strftime("%Y-%m-%d"),
            "opponent": random.choice(opponents),
            "home_away": random.choice(["Casa","Fuera"]),
            "goals_for": gf,
            "goals_against": gc,
            "result": result,
        })
        match_id += 1

matches_df = pd.DataFrame(matches)
matches_df.to_csv(RAW / "matches.csv", index=False, encoding="utf-8-sig")

position_profiles = {
    "POR": {"minutes_mean": 88, "distance": 4.2, "sprints": 2, "load": 140, "xg":0.01, "xa":0.02},
    "DEF": {"minutes_mean": 72, "distance": 8.6, "sprints": 12, "load": 230, "xg":0.05, "xa":0.06},
    "MED": {"minutes_mean": 70, "distance": 9.4, "sprints": 16, "load": 250, "xg":0.12, "xa":0.14},
    "EXT": {"minutes_mean": 66, "distance": 9.8, "sprints": 22, "load": 260, "xg":0.18, "xa":0.15},
    "DEL": {"minutes_mean": 64, "distance": 8.2, "sprints": 18, "load": 235, "xg":0.25, "xa":0.10},
}

records, gps, loads, injuries = [], [], [], []

for _, player in players_df.iterrows():
    team_matches = matches_df[matches_df["team"] == player["team"]].copy()
    appears = np.random.binomial(1, 0.88, len(team_matches))
    if appears.sum() < len(team_matches) * 0.55:
        idx = np.random.choice(len(team_matches), int(len(team_matches) * 0.7), replace=False)
        appears[idx] = 1
    recent_fatigue = 0

    for i, (_, match) in enumerate(team_matches.iterrows()):
        prof = position_profiles[player["position"]]
        if appears[i] == 0:
            minutes = 0
            distance = 0
            sprints = 0
            training_load = max(40, int(np.random.normal(90,25)))
            rpe = max(1, min(10, int(round(np.random.normal(3.5,1.2)))))
            risk = min(0.8, max(0.05, 0.18 + recent_fatigue*0.015 + np.random.normal(0,0.05)))
            status = "No convocado"
            goals = assists = shots = key_passes = 0
            pass_pct = np.nan
            duel_win = np.nan
        else:
            minutes = max(15, min(95, int(np.random.normal(prof["minutes_mean"], 15))))
            distance = max(2.0, np.random.normal(prof["distance"], 1.2))
            sprints = max(0, int(np.random.normal(prof["sprints"], 4)))
            training_load = max(80, int(np.random.normal(prof["load"], 35)))
            rpe = max(3, min(10, int(round(np.random.normal(6.7 + recent_fatigue*0.1, 1.1)))))
            risk = min(0.92, max(0.05, 0.10 + (training_load-150)/500 + (rpe-5)/14 + recent_fatigue*0.01 + np.random.normal(0,0.04)))
            status = "Titular" if minutes >= 60 else "Suplente"
            goals = np.random.binomial(2, min(0.35, prof["xg"] + match["goals_for"]*0.02))
            assists = np.random.binomial(2, min(0.30, prof["xa"] + match["goals_for"]*0.015))
            shots = max(goals, np.random.poisson(1.2 + prof["xg"]*10))
            key_passes = np.random.poisson(1.0 + prof["xa"]*6)
            pass_pct = max(55, min(96, np.random.normal(78 if player["position"]!="POR" else 68, 8)))
            duel_win = max(35, min(85, np.random.normal(57, 10)))

        base_perf = (
            4.2 + minutes/30 + distance*0.16 + sprints*0.05 + goals*1.2 + assists*0.8
            + key_passes*0.18 + (0 if np.isnan(pass_pct) else (pass_pct-70)*0.03)
            + (0 if np.isnan(duel_win) else (duel_win-50)*0.02) - risk*2.2
            - max(0, rpe-7)*0.18 + (1 if match["result"]=="Victoria" else (0.2 if match["result"]=="Empate" else -0.3))
            + np.random.normal(0,0.55)
        )
        performance = max(2.5, min(9.8, round(base_perf, 2)))
        recent_fatigue = max(0, min(10, recent_fatigue + (rpe-6) + (training_load-220)/80 - 0.8))

        records.append({
            "player_id": int(player["player_id"]),
            "player_name": player["player_name"],
            "team": player["team"],
            "position": player["position"],
            "age": int(player["age"]),
            "match_id": int(match["match_id"]),
            "jornada": int(match["jornada"]),
            "match_date": match["match_date"],
            "opponent": match["opponent"],
            "home_away": match["home_away"],
            "result": match["result"],
            "minutes": int(minutes),
            "distance_km": round(distance,2),
            "sprints": int(sprints),
            "training_load": int(training_load),
            "rpe": int(rpe),
            "risk_fatigue": round(risk,2),
            "goals": int(goals),
            "assists": int(assists),
            "shots": int(shots),
            "key_passes": int(key_passes),
            "pass_pct": None if np.isnan(pass_pct) else round(float(pass_pct),1),
            "duel_win_pct": None if np.isnan(duel_win) else round(float(duel_win),1),
            "availability": status,
            "performance_score": performance,
        })

        gps.append({
            "player_id": int(player["player_id"]),
            "player_name": player["player_name"],
            "team": player["team"],
            "session_date": match["match_date"],
            "distance_km": round(distance + np.random.normal(0.4,0.6),2) if minutes > 0 else round(np.random.uniform(2.0,6.0),2),
            "high_speed_distance_m": int(max(0, np.random.normal(sprints*22, 45))) if minutes > 0 else int(np.random.normal(80,25)),
            "accelerations": int(max(0, np.random.normal(sprints*1.6, 6))) if minutes > 0 else int(np.random.normal(8,3)),
        })

        loads.append({
            "player_id": int(player["player_id"]),
            "player_name": player["player_name"],
            "team": player["team"],
            "session_date": match["match_date"],
            "training_load": int(training_load),
            "rpe": int(rpe),
            "wellness": int(max(3, min(10, round(np.random.normal(7.2 - risk*2, 1.2))))),
        })

        if random.random() < risk * 0.08:
            injuries.append({
                "player_id": int(player["player_id"]),
                "player_name": player["player_name"],
                "team": player["team"],
                "injury_date": match["match_date"],
                "injury_type": random.choice(["Sobrecarga","Isquiotibial","Tobillo","Rodilla","Aductor"]),
                "days_out": int(max(3, np.random.normal(12 + risk*10, 6))),
            })

pd.DataFrame(records).to_csv(RAW / "player_matches.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(gps).to_csv(RAW / "gps_sessions.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(loads).to_csv(RAW / "training_load.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(injuries).to_csv(RAW / "injuries.csv", index=False, encoding="utf-8-sig")

print("Datos generados en data/raw")
