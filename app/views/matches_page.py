"""
Otteluohjelma: tulevat ja pelatut CS2-ottelut.
Otteluita voi lisätä, muokata ja merkitä pelatuiksi.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from data.loader import load_matches, save_matches, load_teams


def render():
    st.title("Otteluohjelma")

    matches = load_matches()
    teams = load_teams()
    team_names = [t["name"] for t in teams]
    team_map = {t["name"]: t["id"] for t in teams}

    # ── Lisää uusi ottelu ────────────────────────────────────────────────────
    with st.expander("➕ Lisää ottelu"):
        with st.form("add_match"):
            c1, c2, c3, c4 = st.columns([2, 2, 1, 1.5])
            team_a = c1.selectbox("Joukkue A", team_names, key="new_a")
            team_b_opts = [n for n in team_names if n != team_a]
            team_b = c2.selectbox("Joukkue B", team_b_opts, key="new_b")
            best_of = c3.selectbox("Bo", [1, 3, 5], index=1)
            date = c4.date_input("Päivämäärä")
            tournament = st.text_input("Turnaus", placeholder="esim. IEM Katowice 2026")

            if st.form_submit_button("Lisää", type="primary"):
                matches.append({
                    "id": f"{team_map.get(team_a, team_a)}_{team_map.get(team_b, team_b)}_{date}",
                    "date": str(date),
                    "tournament": tournament,
                    "team_a": team_a,
                    "team_b": team_b,
                    "team_a_id": team_map.get(team_a, ""),
                    "team_b_id": team_map.get(team_b, ""),
                    "best_of": best_of,
                    "score_a": None,
                    "score_b": None,
                    "result": None,
                    "model_prob_a": None,
                    "notes": "",
                })
                save_matches(matches)
                st.rerun()

    st.divider()

    upcoming = [m for m in matches if m["result"] is None]
    played = [m for m in matches if m["result"] is not None]

    # ── Tulevat ottelut ──────────────────────────────────────────────────────
    st.subheader(f"Tulevat ottelut ({len(upcoming)})")
    if not upcoming:
        st.caption("Ei tulevia otteluita.")
    for m in sorted(upcoming, key=lambda x: x["date"]):
        col_date, col_match, col_bo, col_btn = st.columns([1.2, 3.5, 0.8, 1.5])
        col_date.caption(m["date"])
        col_match.write(f"**{m['team_a']}** vs **{m['team_b']}**")
        if m.get("tournament"):
            col_match.caption(m["tournament"])
        col_bo.write(f"Bo{m['best_of']}")

        b1, b2 = col_btn.columns(2)
        if b1.button("Analysoi →", key=f"anal_{m['id']}"):
            st.session_state["analysis_match"] = m
            st.session_state["page"] = "Analyysi"
            st.rerun()
        if b2.button("🗑", key=f"del_{m['id']}"):
            matches = [x for x in matches if x["id"] != m["id"]]
            save_matches(matches)
            st.rerun()

    st.divider()

    # ── Pelatut ottelut ──────────────────────────────────────────────────────
    st.subheader(f"Pelatut ottelut ({len(played)})")
    if not played:
        st.caption("Ei vielä pelattuja otteluita.")
    for m in sorted(played, key=lambda x: x["date"], reverse=True):
        col_date, col_match, col_result = st.columns([1.2, 3.5, 2])
        col_date.caption(m["date"])
        col_match.write(f"{m['team_a']} vs {m['team_b']}")
        if m.get("tournament"):
            col_match.caption(m["tournament"])
        winner = m["team_a"] if m["result"] == "a" else m["team_b"]
        score = f"{m['score_a']}–{m['score_b']}"
        col_result.write(f"**{winner}** {score}")

    # ── Merkitse tulos ───────────────────────────────────────────────────────
    if upcoming:
        st.divider()
        st.subheader("Merkitse tulos")
        match_labels = [f"{m['date']} · {m['team_a']} vs {m['team_b']}" for m in upcoming]
        sel = st.selectbox("Ottelu", match_labels)
        sel_m = upcoming[match_labels.index(sel)]

        with st.form("result_form"):
            rc1, rc2 = st.columns(2)
            sc_a = rc1.number_input(f"{sel_m['team_a']} kartat", 0, 5, 0)
            sc_b = rc2.number_input(f"{sel_m['team_b']} kartat", 0, 5, 0)
            if st.form_submit_button("Tallenna tulos", type="primary"):
                for m in matches:
                    if m["id"] == sel_m["id"]:
                        m["score_a"] = sc_a
                        m["score_b"] = sc_b
                        m["result"] = "a" if sc_a > sc_b else "b"
                save_matches(matches)
                st.rerun()
