"""
Defect Prediction Page - Sensor input form → ML prediction → explanation
"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from dashboard.components.utils import api_post, api_get, inject_css, section_header, badge

PARAM_RANGES = {
    "temperature":       {"min": 20.0, "max": 120.0, "default": 72.0, "step": 0.5, "unit": "°C"},
    "pressure":          {"min": 0.5,  "max": 8.0,   "default": 3.5,  "step": 0.1, "unit": "bar"},
    "vibration":         {"min": 0.0,  "max": 6.0,   "default": 0.8,  "step": 0.05,"unit": "mm/s"},
    "speed":             {"min": 500,  "max": 2500,  "default": 1500, "step": 50,  "unit": "RPM"},
    "humidity":          {"min": 10.0, "max": 90.0,  "default": 45.0, "step": 1.0, "unit": "%"},
    "power_consumption": {"min": 2.0,  "max": 50.0,  "default": 15.0, "step": 0.5, "unit": "kW"},
    "cycle_time":        {"min": 2.0,  "max": 30.0,  "default": 10.0, "step": 0.5, "unit": "s"},
    "production_rate":   {"min": 30.0, "max": 180.0, "default": 105.0,"step": 1.0, "unit": "u/hr"},
}

RISK_COLORS = {"Normal": "#3fb950", "Warning": "#d29922", "Critical": "#f85149", "Unknown": "#8b949e"}


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">🔍 Defect Prediction</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#8b949e;">Enter sensor parameters to get an ML-based defect risk assessment</p>',
                unsafe_allow_html=True)

    # ── Input Options ───────────────────────────────────────────────────────
    input_mode = st.radio("Input Mode", ["Manual Entry", "Use Live Sensor Reading"], horizontal=True)

    sensor_params = {}

    if input_mode == "Use Live Sensor Reading":
        data = api_get("/api/sensors/latest")
        machine_id = st.selectbox("Machine", ["M001", "M002", "M003", "M004", "M005"])
        if data:
            simulated = data.get("simulated", [])
            reading = next((r for r in simulated if r.get("machine_id") == machine_id), None)
            if reading:
                sensor_params = {p: reading.get(p, cfg["default"])
                                 for p, cfg in PARAM_RANGES.items()}
                st.success(f"Loaded live reading from {machine_id} ✓")
                df_preview = pd.DataFrame([sensor_params])
                st.dataframe(df_preview, use_container_width=True, hide_index=True)
    else:
        machine_id = st.selectbox("Machine", ["M001", "M002", "M003", "M004", "M005"])
        st.markdown("#### Sensor Parameters")
        col1, col2 = st.columns(2)
        params_list = list(PARAM_RANGES.items())
        for i, (param, cfg) in enumerate(params_list):
            col = col1 if i % 2 == 0 else col2
            with col:
                val = st.slider(
                    f"{param.replace('_', ' ').title()} ({cfg['unit']})",
                    min_value=float(cfg["min"]),
                    max_value=float(cfg["max"]),
                    value=float(cfg["default"]),
                    step=float(cfg["step"]),
                )
                sensor_params[param] = val

    # ── Run Prediction ──────────────────────────────────────────────────────
    if st.button("🚀 Run Defect Prediction", type="primary", use_container_width=True):
        with st.spinner("Running ML prediction and generating explanation …"):
            result = api_post("/api/predictions", {
                "sensor_params": sensor_params,
                "machine_id": machine_id,
            })

        if result:
            _display_prediction_result(result)
    else:
        st.info("Configure sensor parameters above and click **Run Defect Prediction**.")


def _display_prediction_result(result: dict):
    prob  = result.get("defect_probability", 0)
    risk  = result.get("risk_level", "Unknown")
    conf  = result.get("confidence_score", 0)
    color = RISK_COLORS.get(risk, "#8b949e")

    st.markdown("---")
    section_header("Prediction Result")

    c1, c2, c3 = st.columns(3)
    with c1:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=round(prob * 100, 1),
            title={"text": "Defect Probability %", "font": {"color": "#e6edf3", "size": 14}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#8b949e"},
                "bar":  {"color": color},
                "steps": [
                    {"range": [0, 35],  "color": "#1a4a2e"},
                    {"range": [35, 65], "color": "#2d1f00"},
                    {"range": [65, 100],"color": "#2d0000"},
                ],
                "threshold": {"line": {"color": color, "width": 3},
                              "thickness": 0.75, "value": prob * 100},
            },
        ))
        fig_gauge.update_layout(paper_bgcolor="#161b22", font_color="#e6edf3",
                                height=220, margin=dict(l=15, r=15, t=40, b=15))
        st.plotly_chart(fig_gauge, use_container_width=True)

    with c2:
        st.markdown(f"""
        <div class="metric-card" style="margin-top:40px;">
            <div class="label">Risk Level</div>
            <div class="value" style="color:{color};">{risk}</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-card" style="margin-top:40px;">
            <div class="label">Model Confidence</div>
            <div class="value">{conf:.1%}</div>
        </div>""", unsafe_allow_html=True)

    # Feature Importance
    fi = result.get("feature_importance", {})
    if fi:
        section_header("Top Contributing Parameters")
        fi_sorted = sorted(fi.items(), key=lambda x: x[1], reverse=True)[:8]
        labels = [k.replace("_", " ").title() for k, _ in fi_sorted]
        values = [v for _, v in fi_sorted]
        bar_colors = ["#f85149" if v > 0.15 else "#d29922" if v > 0.08 else "#58a6ff" for v in values]
        fig_fi = go.Figure(go.Bar(
            x=values, y=labels, orientation="h",
            marker_color=bar_colors,
            text=[f"{v:.3f}" for v in values], textposition="outside",
        ))
        fig_fi.update_layout(
            paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
            font_color="#e6edf3", height=280,
            xaxis=dict(gridcolor="#21262d", title="Importance"),
            yaxis=dict(gridcolor="#21262d"),
            margin=dict(l=20, r=30, t=10, b=20),
        )
        st.plotly_chart(fig_fi, use_container_width=True)

    # Anomaly info
    anom = result.get("anomaly_result", {})
    if anom.get("threshold_alerts"):
        section_header("Threshold Alerts")
        for alert in anom["threshold_alerts"]:
            sev = alert.get("severity", "low")
            box_cls = "crit-box" if sev == "critical" else "warn-box" if sev in ("high", "medium") else "info-box"
            st.markdown(f"""
            <div class="{box_cls}">
                <strong>{alert['parameter'].replace('_',' ').title()}</strong>:
                {alert['actual_value']} (Expected: {alert['expected_range']})
                — Severity: {sev.upper()}
            </div>""", unsafe_allow_html=True)

    # Gemini explanation
    explanation = result.get("explanation", "")
    if explanation:
        section_header("AI Explanation")
        st.markdown(f"""
        <div class="info-box">
        🤖 <strong>Gemini Analysis</strong><br/><br/>
        {explanation.replace(chr(10), '<br/>')}
        </div>""", unsafe_allow_html=True)

    models_available = result.get("models_available", False)
    if not models_available:
        st.warning("⚠️ ML models not trained. Run `python -m backend.ml.train_models` for accurate predictions. "
                   "Currently using rule-based heuristic fallback.")
