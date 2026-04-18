"""
Vedot: vetorekisteri seuranta- ja ROI-laskentaa varten.
"""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from data.loader import load_bets, save_bets


def render():
    st.title("Vedot")

    bets = load_bets()
    open_bets = [b for b in bets if b.get("settled") is None]
    settled = [b for b in bets if b.get("settled") is not None]

    total_pl = sum(b.get("profit_units", 0) or 0 for b in settled)
    total_staked = sum(b.get("stake_units", 0) or 0 for b in settled)
    roi = (total_pl / total_staked * 100) if total_staked else 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avoimet vedot", len(open_bets))
    c2.metric("Selvitetty", len(settled))
    c3.metric("P/L (u)", f"{total_pl:+.2f}" if settled else "—")
    c4.metric("ROI", f"{roi:.1f}%" if settled else "—")

    st.divider()

    # ── Lisää veto ───────────────────────────────────────────────────────────
    with st.expander("➕ Lisää veto"):
        with st.form("add_bet"):
            bc1, bc2 = st.columns(2)
            match = bc1.text_input("Ottelu", placeholder="esim. NaVi vs G2")
            market = bc2.text_input("Markkina", placeholder="esim. Voittaja — NaVi")
            bc3, bc4, bc5 = st.columns(3)
            bookmaker = bc3.text_input("Vedonlyöntisivu", placeholder="Pinnacle")
            odds = bc4.number_input("Kerroin", min_value=1.01, value=2.0, step=0.01, format="%.2f")
            stake = bc5.number_input("Panos (u)", min_value=0.1, value=1.0, step=0.1, format="%.1f")
            bc6, bc7 = st.columns(2)
            model_prob = bc6.number_input("Mallin tod.näk. (%)", 0.0, 100.0, 50.0, step=0.1)
            date_placed = bc7.date_input("Päivämäärä")
            rationale = st.text_area("Perustelu", height=80)

            if st.form_submit_button("Lisää veto", type="primary") and match:
                ev = (model_prob / 100 * odds - 1) * 100
                bets.append({
                    "id": f"{match}_{date_placed}_{market}".replace(" ", "_"),
                    "date_placed": str(date_placed),
                    "match": match,
                    "market": market,
                    "bookmaker": bookmaker,
                    "odds": odds,
                    "model_prob": round(model_prob / 100, 4),
                    "ev_percent": round(ev, 2),
                    "stake_units": stake,
                    "rationale": rationale,
                    "settled": None,
                    "result": None,
                    "profit_units": None,
                })
                save_bets(bets)
                st.rerun()

    st.divider()

    if not bets:
        st.info("Ei vielä rekisteröityjä vetoja.")
        return

    # ── Avoimet vedot ────────────────────────────────────────────────────────
    if open_bets:
        st.subheader("Avoimet vedot")
        for b in sorted(open_bets, key=lambda x: x["date_placed"]):
            col_date, col_match, col_market, col_odds, col_ev, col_btns = st.columns([1.2, 2.5, 2, 1, 1, 2])
            col_date.caption(b["date_placed"])
            col_match.write(f"**{b['match']}**")
            col_market.write(b["market"])
            col_odds.write(f"{b['odds']:.2f}")
            ev = b.get("ev_percent", 0) or 0
            col_ev.write(f"{ev:+.1f}%")

            b1, b2 = col_btns.columns(2)
            if b1.button("Voitto", key=f"win_{b['id']}"):
                _settle(bets, b["id"], "Voitto", b["stake_units"] * (b["odds"] - 1))
                save_bets(bets)
                st.rerun()
            if b2.button("Tappio", key=f"loss_{b['id']}"):
                _settle(bets, b["id"], "Tappio", -b["stake_units"])
                save_bets(bets)
                st.rerun()

        st.divider()

    # ── Vetohistoria ─────────────────────────────────────────────────────────
    if settled:
        st.subheader("Vetohistoria")
        rows = []
        for b in sorted(settled, key=lambda x: x["date_placed"], reverse=True):
            rows.append({
                "Pvm": b["date_placed"],
                "Ottelu": b["match"],
                "Markkina": b["market"],
                "Sivusto": b["bookmaker"],
                "Kerroin": b["odds"],
                "Malli %": round(b["model_prob"] * 100, 1),
                "EV %": b.get("ev_percent"),
                "Panos": b["stake_units"],
                "Tulos": b["result"],
                "P/L (u)": b["profit_units"],
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, hide_index=True, use_container_width=True,
                     column_config={
                         "Kerroin": st.column_config.NumberColumn(format="%.2f"),
                         "EV %": st.column_config.NumberColumn(format="%+.1f"),
                         "P/L (u)": st.column_config.NumberColumn(format="%+.2f"),
                     })


def _settle(bets: list[dict], bet_id: str, result: str, profit: float) -> None:
    for b in bets:
        if b["id"] == bet_id:
            b["settled"] = result
            b["result"] = result
            b["profit_units"] = round(profit, 2)
