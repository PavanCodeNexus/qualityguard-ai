"""
Overview Page - KPIs, machine status, recent predictions
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from dashboard.components.utils import api_get, inject_css, metric_card, badge, section_header


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">📊 Production Overview</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#8b949e;">Real-time manufacturing quality control dashboard</p>',
                unsafe_allow_html=True)

    summary = api_get("/api/dashboard/summary")
    machines = api_get("/api/machines")

    if summary:
        prod = summary.get("production", {})
        alerts_info = summary.get("alerts", {})
        mach_info = summary.get("machines", {})

        # ── KPI Cards ──────────────────────────────────────────────────
        c1, c2, c3, c4, c5, c6 = st.columns(6)
        with c1:
            st.markdown(metric_card("Total Units", f"{prod.get('total_units', 0):,}"), unsafe_allow_html=True)
        with c2:
            st.markdown(metric_card("Good Units", f"{prod.get('good_units', 0):,}", "green"), unsafe_allow_html=True)
        with c3:
            dv = prod.get('defective_units', 0)
            st.markdown(metric_card("Defective", f"{dv:,}", "red" if dv > 0 else "green"), unsafe_allow_html=True)
        with c4:
            dr = prod.get('defect_rate', 0)
            color = "red" if dr > 5 else "amber" if dr > 2 else "green"
            st.markdown(metric_card("Defect Rate", f"{dr:.2f}%", color), unsafe_allow_html=True)
        with c5:
            qs = prod.get('avg_quality_score', 95)
            color = "green" if qs >= 90 else "amber" if qs >= 75 else "red"
            st.markdown(metric_card("Avg Quality", f"{qs:.1f}", color), unsafe_allow_html=True)
        with c6:
            ac = alerts_info.get('active', 0)
            st.markdown(metric_card("Active Alerts", str(ac), "red" if ac > 0 else "green"), unsafe_allow_html=True)

        # ── Machine Status ─────────────────────────────────────────────
        section_header("Machine Fleet Status")
        if machines:
            cols = st.columns(min(len(machines), 5))
            status_colors = {
                "operational": "green",
                "warning": "amber",
                "critical": "red",
                "offline": "grey",
            }
            for i, m in enumerate(machines):
                with cols[i % 5]:
                    status = m.get("status", "unknown")
                    color = status_colors.get(status, "grey")
                    st.markdown(f"""
                    <div class="metric-card">
                        <div style="font-size:1.3rem;">⚙️</div>
                        <div class="label">{m.get('machine_id')}</div>
                        <div style="font-size:0.85rem; font-weight:600; color:#e6edf3; margin:4px 0;">
                            {m.get('name', 'Machine')}
                        </div>
                        {badge(status.upper(), color)}
                    </div>""", unsafe_allow_html=True)

        # ── Fleet Gauge ────────────────────────────────────────────────
        section_header("Fleet Health Gauge")
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=float(prod.get("avg_quality_score", 95)),
            title={"text": "Average Quality Score", "font": {"color": "#e6edf3"}},
            delta={"reference": 90, "increasing": {"color": "#3fb950"},
                   "decreasing": {"color": "#f85149"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#8b949e"},
                "bar":  {"color": "#1f6feb"},
                "steps": [
                    {"range": [0, 60],  "color": "#2d0000"},
                    {"range": [60, 80], "color": "#2d1f00"},
                    {"range": [80, 100],"color": "#1a4a2e"},
                ],
                "threshold": {"line": {"color": "#58a6ff", "width": 3},
                              "thickness": 0.75, "value": 90},
            },
        ))
        fig.update_layout(
            paper_bgcolor="#161b22", font_color="#e6edf3", height=280,
            margin=dict(l=20, r=20, t=40, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── Recent Predictions ─────────────────────────────────────────
        section_header("Recent Defect Predictions")
        preds = summary.get("recent_predictions", [])
        if preds:
            risk_color = {"Normal": "🟢", "Warning": "🟡", "Critical": "🔴"}
            for p in preds:
                risk = p.get("risk_level", "Unknown")
                icon = risk_color.get(risk, "⚪")
                col1, col2, col3, col4 = st.columns([1, 2, 2, 3])
                col1.write(icon)
                col2.write(f"**{risk}**")
                col3.write(f"{p.get('defect_probability', 0):.1%} probability")
                col4.write(p.get("timestamp", "")[:19])
        else:
            st.info("No predictions yet. Run the Defect Prediction or AI Agents page.")
    else:
        st.markdown("""
        <div class="warn-box">
        Backend not reachable. Start the Flask server:<br/>
        <code>python run.py</code>
        </div>""", unsafe_allow_html=True)

        # Show placeholder KPIs
        st.markdown("### Demo Data (Backend Offline)")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Units", "12,450")
        c2.metric("Defect Rate", "3.2%")
        c3.metric("Quality Score", "96.8")
