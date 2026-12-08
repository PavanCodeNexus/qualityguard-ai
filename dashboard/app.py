"""
QualityGuard AI - Streamlit Dashboard Main App
Run: streamlit run dashboard/app.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from dashboard.components.utils import inject_css

st.set_page_config(
    page_title="QualityGuard AI",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# ── Sidebar Navigation ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0 0.5rem;">
        <div style="font-size:2rem;">🏭</div>
        <div style="font-size:1.1rem; font-weight:700; color:#58a6ff;">QualityGuard AI</div>
        <div style="font-size:0.7rem; color:#8b949e; margin-top:2px;">
            Intelligent Quality Control
        </div>
    </div>
    <hr/>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "📊 Overview",
            "📡 Live Monitoring",
            "📈 Quality Analytics",
            "🔍 Defect Prediction",
            "🤖 AI Agents",
            "💬 AI Assistant",
            "📚 Knowledge Base",
            "📋 Reports",
            "⚙️ Settings",
        ],
        label_visibility="collapsed",
    )

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.7rem; color:#8b949e; text-align:center;">
        v1.0.0 · Powered by Gemini AI<br/>
        <span style="color:#d29922;">⚠ Sensor data is simulated</span>
    </div>
    """, unsafe_allow_html=True)

# ── Page Router ─────────────────────────────────────────────────────────────
if page == "📊 Overview":
    from dashboard.pages.overview import render
    render()
elif page == "📡 Live Monitoring":
    from dashboard.pages.live_monitoring import render
    render()
elif page == "📈 Quality Analytics":
    from dashboard.pages.quality_analytics import render
    render()
elif page == "🔍 Defect Prediction":
    from dashboard.pages.defect_prediction import render
    render()
elif page == "🤖 AI Agents":
    from dashboard.pages.ai_agents import render
    render()
elif page == "💬 AI Assistant":
    from dashboard.pages.ai_assistant import render
    render()
elif page == "📚 Knowledge Base":
    from dashboard.pages.knowledge_base import render
    render()
elif page == "📋 Reports":
    from dashboard.pages.reports import render
    render()
elif page == "⚙️ Settings":
    from dashboard.pages.settings import render
    render()
