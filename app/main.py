"""
CS2-vetomalli — Streamlit entry point
"""

import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st

st.set_page_config(
    page_title="CS2-vetomalli",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

from app.views import matches_page, teams_page, analysis_page, bets_page

PAGES = {
    "Otteluohjelma": matches_page,
    "Analyysi":      analysis_page,
    "Joukkueet":     teams_page,
    "Vedot":         bets_page,
}

if "page" not in st.session_state:
    st.session_state["page"] = "Otteluohjelma"
if "team_detail" not in st.session_state:
    st.session_state["team_detail"] = None

with st.sidebar:
    st.title("🎯 CS2-vetomalli")
    st.divider()
    st.markdown("""
    <style>
    div[data-testid="stSidebar"] div[data-testid="stRadio"] > label:first-child { display: none; }
    div[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] { gap: 2px; }
    div[data-testid="stSidebar"] div[data-testid="stRadio"] label {
        padding: 0.45rem 0.75rem; border-radius: 6px; width: 100%;
        font-size: 0.95rem; cursor: pointer;
    }
    div[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.07);
    }
    div[data-testid="stSidebar"] div[data-testid="stRadio"] label[aria-checked="true"] {
        background: rgba(255,255,255,0.12); font-weight: 600;
    }
    div[data-testid="stSidebar"] div[data-testid="stRadio"] label span:first-child { display: none; }
    </style>
    """, unsafe_allow_html=True)

    selected = st.radio("Navigaatio", list(PAGES.keys()),
                        index=list(PAGES.keys()).index(st.session_state["page"]),
                        label_visibility="collapsed")
    if selected != st.session_state["page"]:
        st.session_state["page"] = selected
        st.rerun()

PAGES[st.session_state["page"]].render()
