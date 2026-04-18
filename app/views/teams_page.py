"""
Joukkueet: Elo-rankings, tilastot ja muistiinpanot.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from data.loader import load_teams, save_teams, load_matches
from model.elo import win_probability, odds_from_elo


def render():
    st.title("Joukkueet")

    teams = load_teams()
    matches = load_matches()

    if not teams:
        st.info("Ei joukkueita. Lisää joukkueita alla.")
        _add_team_form(teams)
        return

    # ── Elo-taulukko ─────────────────────────────────────────────────────────
    st.subheader("Elo-ranking")
    sorted_teams = sorted(teams, key=lambda t: t.get("elo", 1000), reverse=True)

    header = st.columns([0.4, 2.5, 1.2, 1.5, 1.5, 1.5])
    for col, lbl in zip(header, ["**#**", "**Joukkue**", "**Alue**", "**Elo**", "**Fair odds**", ""]):
        col.markdown(lbl)
    st.divider()

    for i, t in enumerate(sorted_teams, 1):
        elo = t.get("elo", 1000)
        c_rank, c_name, c_region, c_elo, c_odds, c_btn = st.columns([0.4, 2.5, 1.2, 1.5, 1.5, 1.5])
        c_rank.write(str(i))
        c_name.write(f"**{t['name']}**")
        c_region.write(t.get("region", "–"))
        c_elo.write(f"{elo:.0f}")

        # Fair odds vs. liigan keskivahvuus (1000 Elo)
        odds_win, odds_lose = odds_from_elo(elo, 1000)
        c_odds.write(f"{odds_win:.2f} / {odds_lose:.2f}")

        if c_btn.button("Avaa →", key=f"team_{t['id']}"):
            st.session_state["team_detail"] = t
            st.rerun()

    st.divider()

    # ── Joukkueen tiedot ──────────────────────────────────────────────────────
    if st.session_state.get("team_detail"):
        _render_detail(teams, matches)

    _add_team_form(teams)


def _render_detail(teams: list[dict], matches: list[dict]) -> None:
    t = st.session_state["team_detail"]
    if st.button("← Takaisin"):
        st.session_state["team_detail"] = None
        st.rerun()

    st.subheader(t["name"])

    played = [
        m for m in matches
        if m["result"] is not None and (m["team_a_id"] == t["id"] or m["team_b_id"] == t["id"])
    ]
    wins = sum(
        1 for m in played
        if (m["team_a_id"] == t["id"] and m["result"] == "a") or
           (m["team_b_id"] == t["id"] and m["result"] == "b")
    )
    losses = len(played) - wins

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Elo", f"{t.get('elo', 1000):.0f}")
    c2.metric("Ottelut", len(played))
    c3.metric("Voitot", wins)
    c4.metric("Tappiot", losses)

    if t.get("notes"):
        st.markdown(t["notes"])

    with st.expander("Muokkaa"):
        with st.form(f"edit_{t['id']}"):
            new_elo = st.number_input("Elo", value=float(t.get("elo", 1000)), step=1.0)
            new_region = st.text_input("Alue", value=t.get("region", ""))
            new_notes = st.text_area("Muistiinpanot", value=t.get("notes", ""))
            if st.form_submit_button("💾 Tallenna", type="primary"):
                for team in teams:
                    if team["id"] == t["id"]:
                        team["elo"] = new_elo
                        team["region"] = new_region
                        team["notes"] = new_notes
                save_teams(teams)
                st.session_state["team_detail"] = None
                st.rerun()


def _add_team_form(teams: list[dict]) -> None:
    with st.expander("➕ Lisää joukkue"):
        with st.form("add_team"):
            c1, c2, c3 = st.columns(3)
            name = c1.text_input("Nimi", placeholder="esim. Natus Vincere")
            short = c2.text_input("Lyhenne", placeholder="esim. NaVi")
            region = c3.selectbox("Alue", ["EU", "NA", "APAC", "SA", "CIS", "Muu"])
            if st.form_submit_button("Lisää joukkue", type="primary") and name:
                teams.append({
                    "id": name.lower().replace(" ", "_"),
                    "name": name,
                    "short": short,
                    "region": region,
                    "hltv_id": None,
                    "elo": 1000,
                    "notes": "",
                })
                save_teams(teams)
                st.rerun()
