"""
Analyysi: Elo-pohjainen voittotodennäköisyys valitulle ottelulle.
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from data.loader import load_teams
from model.elo import win_probability, odds_from_elo


def render():
    st.title("Analyysi")

    teams = load_teams()
    if not teams:
        st.info("Lisää joukkueita ensin Joukkueet-sivulla.")
        return

    team_names = [t["name"] for t in teams]
    team_map = {t["name"]: t for t in teams}

    # Esitäytä otteluohjelmasta navigoitaessa
    preset = st.session_state.pop("analysis_match", None)

    col1, col2 = st.columns(2)
    with col1:
        default_a = preset["team_a"] if preset and preset["team_a"] in team_names else team_names[0]
        name_a = st.selectbox("Joukkue A", team_names,
                              index=team_names.index(default_a), key="sel_a")
    with col2:
        opts_b = [n for n in team_names if n != name_a]
        default_b = preset["team_b"] if preset and preset["team_b"] in opts_b else opts_b[0]
        name_b = st.selectbox("Joukkue B", opts_b,
                              index=opts_b.index(default_b), key="sel_b")

    t_a = team_map[name_a]
    t_b = team_map[name_b]

    with st.expander("Malliparametrit", expanded=False):
        elo_a = st.slider(f"{name_a} Elo", 500, 2000, int(t_a.get("elo", 1000)), step=10)
        elo_b = st.slider(f"{name_b} Elo", 500, 2000, int(t_b.get("elo", 1000)), step=10)
        best_of = st.selectbox("Bo-formaatti", [1, 3, 5], index=1)

    p_a = win_probability(elo_a, elo_b)
    p_b = 1 - p_a
    fair_a, fair_b = odds_from_elo(elo_a, elo_b)

    st.divider()
    st.subheader("Voittotodennäköisyydet")
    c1, c2 = st.columns(2)
    c1.metric(name_a, f"{p_a*100:.1f}%", f"Fair odds {fair_a:.2f}")
    c2.metric(name_b, f"{p_b*100:.1f}%", f"Fair odds {fair_b:.2f}")

    st.divider()
    _plot_elo_bar(name_a, name_b, p_a, p_b)

    # ── Vedosanalyysi ────────────────────────────────────────────────────────
    st.divider()
    st.subheader("Vedosanalyysi")
    st.caption("Syötä vedonlyöntisivun kertoimet EV-laskentaa varten.")
    with st.form("bet_analysis"):
        bc1, bc2 = st.columns(2)
        book_a = bc1.number_input(f"{name_a} kerroin", min_value=1.01, value=2.0, step=0.01, format="%.2f")
        book_b = bc2.number_input(f"{name_b} kerroin", min_value=1.01, value=2.0, step=0.01, format="%.2f")
        analyzed = st.form_submit_button("Laske EV")

    if analyzed:
        ev_a = (p_a * book_a - 1) * 100
        ev_b = (p_b * book_b - 1) * 100
        ec1, ec2 = st.columns(2)
        ec1.metric(f"EV ({name_a})", f"{ev_a:+.1f}%",
                   delta_color="normal" if ev_a >= 0 else "inverse")
        ec2.metric(f"EV ({name_b})", f"{ev_b:+.1f}%",
                   delta_color="normal" if ev_b >= 0 else "inverse")

        vig = (1/book_a + 1/book_b - 1) * 100
        st.caption(f"Kirjan marginaali: {vig:.1f}%")


def _plot_elo_bar(name_a: str, name_b: str, p_a: float, p_b: float) -> None:
    fig = go.Figure(go.Bar(
        x=[name_a, name_b],
        y=[round(p_a * 100, 1), round(p_b * 100, 1)],
        marker_color=["#1565c0", "#b71c1c"],
        text=[f"{p_a*100:.1f}%", f"{p_b*100:.1f}%"],
        textposition="outside",
    ))
    fig.update_layout(
        yaxis=dict(range=[0, 100], title="Tod.näk. (%)"),
        margin=dict(l=20, r=20, t=20, b=20),
        height=300,
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)
