"""
QualityGuard AI - Shared dashboard utilities: API client + CSS
"""
import os
import requests
import streamlit as st

API_BASE = os.getenv("DASHBOARD_API_URL", "http://localhost:5000")
REQUEST_TIMEOUT = 15


def api_get(endpoint: str, params: dict | None = None) -> dict | None:
    try:
        r = requests.get(f"{API_BASE}{endpoint}", params=params, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error(f"⚠️ Cannot connect to backend at {API_BASE}. Run `python run.py` first.")
        return None
    except Exception as e:
        st.error(f"API error ({endpoint}): {e}")
        return None


def api_post(endpoint: str, payload: dict) -> dict | None:
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error(f"⚠️ Cannot connect to backend at {API_BASE}. Run `python run.py` first.")
        return None
    except Exception as e:
        st.error(f"API error ({endpoint}): {e}")
        return None


DARK_CSS = """
<style>
/* ── Global ── */
[data-testid="stAppViewContainer"] {
    background: #0d1117;
    color: #e6edf3;
}
[data-testid="stSidebar"] {
    background: #161b22;
    border-right: 1px solid #30363d;
}
[data-testid="stSidebar"] .stRadio > label {
    color: #8b949e;
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* ── Metric cards ── */
.metric-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    text-align: center;
    margin-bottom: 0.5rem;
}
.metric-card .label {
    font-size: 0.75rem;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.3rem;
}
.metric-card .value {
    font-size: 2rem;
    font-weight: 700;
    color: #58a6ff;
}
.metric-card .value.green  { color: #3fb950; }
.metric-card .value.amber  { color: #d29922; }
.metric-card .value.red    { color: #f85149; }

/* ── Status badges ── */
.badge {
    display: inline-block;
    padding: 0.2rem 0.7rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.badge-green    { background: #1a4a2e; color: #3fb950; border: 1px solid #3fb950; }
.badge-amber    { background: #3d2e00; color: #d29922; border: 1px solid #d29922; }
.badge-red      { background: #4a1515; color: #f85149; border: 1px solid #f85149; }
.badge-blue     { background: #0d2a4a; color: #58a6ff; border: 1px solid #58a6ff; }
.badge-grey     { background: #21262d; color: #8b949e; border: 1px solid #30363d; }

/* ── Section headers ── */
.section-header {
    border-left: 3px solid #58a6ff;
    padding-left: 0.75rem;
    margin: 1.5rem 0 1rem;
    color: #e6edf3;
    font-size: 1.1rem;
    font-weight: 600;
}

/* ── Info box ── */
.info-box {
    background: #0d2a4a;
    border: 1px solid #1f6feb;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin: 0.5rem 0;
    color: #cae8ff;
    font-size: 0.9rem;
}
.warn-box {
    background: #2d1f00;
    border: 1px solid #9e6a03;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin: 0.5rem 0;
    color: #e3b341;
    font-size: 0.9rem;
}
.crit-box {
    background: #2d0000;
    border: 1px solid #da3633;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin: 0.5rem 0;
    color: #ff7b72;
    font-size: 0.9rem;
}

/* ── Chat ── */
.chat-user {
    background: #1f2d40;
    border-radius: 10px 10px 2px 10px;
    padding: 0.6rem 1rem;
    margin: 0.3rem 0 0.3rem auto;
    max-width: 80%;
    color: #cae8ff;
}
.chat-assistant {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px 10px 10px 2px;
    padding: 0.6rem 1rem;
    margin: 0.3rem auto 0.3rem 0;
    max-width: 90%;
    color: #e6edf3;
}

/* ── Misc ── */
.stButton > button {
    background: #1f6feb !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}
.stButton > button:hover {
    background: #388bfd !important;
}
hr { border-color: #30363d; }
</style>
"""


def inject_css():
    st.markdown(DARK_CSS, unsafe_allow_html=True)


def metric_card(label: str, value: str, color: str = "") -> str:
    color_cls = f" {color}" if color else ""
    return f"""
<div class="metric-card">
  <div class="label">{label}</div>
  <div class="value{color_cls}">{value}</div>
</div>"""


def badge(text: str, level: str = "blue") -> str:
    return f'<span class="badge badge-{level}">{text}</span>'


def section_header(title: str) -> None:
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)
