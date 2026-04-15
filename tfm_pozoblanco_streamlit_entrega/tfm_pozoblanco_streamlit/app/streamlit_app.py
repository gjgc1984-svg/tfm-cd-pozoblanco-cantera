
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.auth import require_login, logout_button
from src.loaders import load_processed_data, load_raw_data, load_models
from src.ml import prepare_latest_player_snapshot, recommendation_from_row
from src.pdf_export import build_summary_pdf

st.set_page_config(
    page_title="Cantera C.D. Pozoblanco",
    page_icon="⚽",
    layout="wide"
)

require_login()
logout_button()

@st.cache_data
def get_processed():
    return load_processed_data()

@st.cache_data
def get_raw():
    return load_raw_data()

@st.cache_resource
def get_models():
    return load_models()

df = get_processed()
raw = get_raw()
performance_bundle, fatigue_bundle = get_models()
latest_snapshot = prepare_latest_player_snapshot(df, fatigue_bundle, performance_bundle)

st.sidebar.title("Menú")
page = st.sidebar.radio("Ir a", ["Home", "Stats", "Machine Learning", "Recursos"])

st.sidebar.markdown("---")
teams = sorted(df["team"].dropna().unique().tolist())
team_filter = st.sidebar.multiselect("Equipo", teams, default=teams)
player_text = st.sidebar.text_input("Buscar jugador")
positions = sorted(df["position"].dropna().unique().tolist())
position_filter = st.sidebar.multiselect("Posición", positions, default=positions)
min_minutes = int(st.sidebar.slider("Mínimo de minutos", 0, 95, 0))
date_min = pd.to_datetime(df["match_date"]).min().date()
date_max = pd.to_datetime(df["match_date"]).max().date()
date_range = st.sidebar.date_input("Rango de fechas", value=(date_min, date_max))
only_high_fatigue = st.sidebar.checkbox("Solo fatiga media/alta", value=False)

filtered = df[
    df["team"].isin(team_filter)
    & df["position"].isin(position_filter)
    & (df["minutes"] >= min_minutes)
].copy()

if player_text:
    filtered = filtered[filtered["player_name"].str.contains(player_text, case=False, na=False)]

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered = filtered[(filtered["match_date"] >= start_date) & (filtered["match_date"] <= end_date)]

latest_filtered = latest_snapshot[
    latest_snapshot["team"].isin(team_filter)
    & latest_snapshot["position"].isin(position_filter)
].copy()
if player_text:
    latest_filtered = latest_filtered[latest_filtered["player_name"].str.contains(player_text, case=False, na=False)]
if only_high_fatigue:
    latest_filtered = latest_filtered[latest_filtered["fatigue_probability"] >= 0.40]

st.title("Plataforma inteligente de cantera - C.D. Pozoblanco")
st.caption("Caso de uso principal: equipo juvenil, con visión global de toda la cantera.")

if page == "Home":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jugadores", int(raw["players"]["player_id"].nunique()))
    c2.metric("Equipos", int(raw["players"]["team"].nunique()))
    c3.metric("Partidos analizados", int(raw["matches"]["match_id"].nunique()))
    c4.metric("Registros jugador-partido", int(filtered.shape[0]))

    st.markdown(
        """
        Esta herramienta centraliza información útil para la coordinación de cantera:
        rendimiento por jugador, minutos, carga, métricas GPS, disponibilidad e indicadores
        predictivos para apoyar decisiones deportivas.
        """
    )

    col1, col2 = st.columns((1.1, 1))
    with col1:
        team_summary = (
            filtered.groupby("team", as_index=False)
            .agg(
                rendimiento_medio=("performance_score", "mean"),
                minutos_medios=("minutes", "mean"),
                carga_media=("training_load", "mean"),
            )
            .sort_values("rendimiento_medio", ascending=False)
        )
        fig = px.bar(
            team_summary,
            x="team",
            y="rendimiento_medio",
            color="team",
            title="Rendimiento medio por equipo",
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        latest_team = (
            latest_filtered.groupby("team", as_index=False)
            .agg(
                pred_rend=("expected_next_performance", "mean"),
                fatiga_media=("fatigue_probability", "mean"),
            )
        )
        fig2 = px.scatter(
            latest_team,
            x="fatiga_media",
            y="pred_rend",
            size="pred_rend",
            color="team",
            title="Balance entre rendimiento esperado y fatiga",
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Jugadores con mejor previsión reciente")
    preview = latest_filtered[["player_name", "team", "position", "expected_next_performance", "fatigue_label"]].copy()
    preview["expected_next_performance"] = preview["expected_next_performance"].round(2)
    st.dataframe(preview.sort_values("expected_next_performance", ascending=False).head(12), use_container_width=True)

elif page == "Stats":
    st.subheader("Dashboard de rendimiento y carga")
    left, right = st.columns((1.1, 0.9))
    with left:
        player_trend = (
            filtered.groupby(["match_date", "team"], as_index=False)["performance_score"]
            .mean()
        )
        fig = px.line(
            player_trend,
            x="match_date",
            y="performance_score",
            color="team",
            markers=True,
            title="Evolución temporal del rendimiento",
        )
        st.plotly_chart(fig, use_container_width=True)

        fig2 = px.box(
            filtered,
            x="position",
            y="minutes",
            color="position",
            title="Distribución de minutos por posición",
        )
        st.plotly_chart(fig2, use_container_width=True)

    with right:
        gps_join = raw["gps"].copy()
        gps_join["session_date"] = pd.to_datetime(gps_join["session_date"])
        gps_join = gps_join[gps_join["team"].isin(team_filter)]
        fig3 = px.scatter(
            gps_join,
            x="distance_km",
            y="high_speed_distance_m",
            color="team",
            hover_data=["player_name"],
            title="Relación entre distancia total y alta velocidad",
        )
        st.plotly_chart(fig3, use_container_width=True)

        injuries = raw["injuries"]
        if not injuries.empty:
            inj = injuries[injuries["team"].isin(team_filter)].groupby("team", as_index=False).size()
            fig4 = px.bar(inj, x="team", y="size", color="team", title="Incidencias registradas por equipo")
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No hay incidencias registradas en la muestra actual.")

    st.subheader("Tabla interactiva")
    table_cols = [
        "player_name","team","position","match_date","minutes","training_load",
        "rpe","risk_fatigue","performance_score"
    ]
    display_df = filtered[table_cols].copy().sort_values("match_date", ascending=False)
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    if st.button("Exportar resumen actual a PDF"):
        metrics = {
            "Equipos seleccionados": ", ".join(team_filter),
            "Registros filtrados": len(filtered),
            "Rendimiento medio": round(filtered["performance_score"].mean(), 2) if not filtered.empty else 0,
            "Carga media": round(filtered["training_load"].mean(), 2) if not filtered.empty else 0,
        }
        pdf_path = build_summary_pdf(
            title="Resumen de cantera - C.D. Pozoblanco",
            subtitle="Informe generado desde la app Streamlit del TFM.",
            metrics=metrics,
            table_rows=latest_filtered.to_dict("records"),
        )
        with open(pdf_path, "rb") as f:
            st.download_button("Descargar PDF", data=f.read(), file_name="resumen_cantera_pozoblanco.pdf", mime="application/pdf")

elif page == "Machine Learning":
    st.subheader("Métrica predictiva principal")
    st.markdown(
        """
        El modelo clasifica la **probabilidad de fatiga media/alta en la siguiente sesión**
        y estima el **rendimiento esperado del jugador** a partir de variables de minutos, carga,
        RPE, distancia, sprints y forma reciente.
        """
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Accuracy clasificador", f'{fatigue_bundle["metrics"]["accuracy"]:.2f}')
    c2.metric("F1-score clasificador", f'{fatigue_bundle["metrics"]["f1"]:.2f}')
    c3.metric("AUC clasificador", f'{fatigue_bundle["metrics"]["auc"]:.2f}')

    selected_team = st.selectbox("Equipo para priorización", team_filter if team_filter else teams, index=0)
    team_view = latest_filtered[latest_filtered["team"] == selected_team].copy()

    fig = px.bar(
        team_view.sort_values("fatigue_probability", ascending=False),
        x="player_name",
        y="fatigue_probability",
        color="fatigue_label",
        title=f"Probabilidad estimada de fatiga - {selected_team}",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top prioridades del cuerpo técnico")
    team_view["recommendation"] = team_view.apply(recommendation_from_row, axis=1)
    ml_table = team_view[[
        "player_name","position","fatigue_probability","fatigue_label",
        "expected_next_performance","recommendation"
    ]].copy()
    ml_table["fatigue_probability"] = ml_table["fatigue_probability"].round(2)
    ml_table["expected_next_performance"] = ml_table["expected_next_performance"].round(2)
    st.dataframe(ml_table.sort_values(["fatigue_probability", "expected_next_performance"], ascending=[False, False]), use_container_width=True)

elif page == "Recursos":
    st.subheader("Recursos del proyecto")
    st.markdown(
        """
        - **Aplicación**: pendiente de despliegue en Streamlit Cloud  
        - **Repositorio GitHub**: pendiente de subir  
        - **Video explicativo**: pendiente de grabación y subida a YouTube  
        - **Código ZIP**: incluido en la entrega local de este proyecto
        """
    )

    st.markdown("### Variables disponibles")
    st.write(sorted(df.columns.tolist()))
