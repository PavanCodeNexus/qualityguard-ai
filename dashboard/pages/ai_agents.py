"""
AI Agents Page - Run the full 4-agent pipeline and view results
"""
import json
import streamlit as st
from dashboard.components.utils import api_post, api_get, inject_css, section_header, badge


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">🤖 AI Agents</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box">
    The <strong>QualityGuard Multi-Agent System</strong> runs four specialized AI agents in sequence:
    <br/>📡 Process Monitoring → 🔬 Quality Analysis → 🔍 Defect Prediction → ⚙️ Process Optimization
    </div>""", unsafe_allow_html=True)

    # Architecture diagram
    section_header("Agent Pipeline Architecture")
    st.markdown("""
    ```
    Production Data
         │
         ▼
    ┌─────────────────────┐
    │  Agent 1: Process   │  → Sensor validation, threshold alerts
    │  Monitoring Agent   │
    └──────────┬──────────┘
               │
               ▼
    ┌─────────────────────┐
    │  Agent 2: Quality   │  → Deviation analysis, Gemini quality assessment
    │  Analysis Agent     │
    └──────────┬──────────┘
               │
               ▼
    ┌─────────────────────┐
    │  Agent 3: Defect    │  → ML model prediction + Gemini explanation
    │  Prediction Agent   │
    └──────────┬──────────┘
               │
               ▼
    ┌─────────────────────┐
    │  Agent 4: Process   │  → Root causes + corrective actions + maintenance
    │  Optimization Agent │
    └──────────┬──────────┘
               │
               ▼
         Final Quality Report
    ```
    """)

    # Run controls
    section_header("Run Agent Pipeline")
    col_a, col_b = st.columns([2, 1])
    with col_a:
        use_simulated = st.toggle("Use simulated sensor data", value=True)
        batch_id = st.text_input("Batch ID (optional)", placeholder="BATCH-2024-001")
    with col_b:
        st.write("")
        st.write("")
        run_btn = st.button("▶ Run Full Pipeline", type="primary", use_container_width=True)

    if run_btn:
        with st.spinner("Running 4-agent pipeline … this may take 15-30 seconds"):
            payload = {
                "batch_id":    batch_id or None,
                "rag_context": "",
            }
            if not use_simulated:
                # Allow user to paste custom JSON
                payload["sensor_data"] = []  # Will be replaced by backend simulated data
            result = api_post("/api/agents/run", payload)

        if result:
            _display_pipeline_result(result)
    else:
        st.info("Click **Run Full Pipeline** to execute all 4 agents with current production data.")


def _display_pipeline_result(result: dict):
    st.markdown("---")
    section_header("Pipeline Execution Results")

    # Execution summary
    exec_ms = result.get("execution_ms", 0)
    stages  = result.get("stages", {})

    cols = st.columns(5)
    stage_names = {
        "monitoring":        ("📡", "Monitoring"),
        "quality_analysis":  ("🔬", "Quality"),
        "defect_prediction": ("🔍", "Prediction"),
        "optimization":      ("⚙️", "Optimization"),
    }
    for i, (key, (icon, label)) in enumerate(stage_names.items()):
        stage = stages.get(key, {})
        status = stage.get("status", "pending")
        with cols[i]:
            color = "#3fb950" if status == "success" else "#f85149"
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size:1.5rem;">{icon}</div>
                <div class="label">{label}</div>
                <div class="value" style="color:{color}; font-size:1rem;">
                    {"✓ Done" if status == "success" else "✗ Error"}
                </div>
            </div>""", unsafe_allow_html=True)
    with cols[4]:
        st.markdown(f"""
        <div class="metric-card">
            <div style="font-size:1.5rem;">⏱️</div>
            <div class="label">Total Time</div>
            <div class="value" style="font-size:1rem;">{exec_ms}ms</div>
        </div>""", unsafe_allow_html=True)

    # Final report
    final = result.get("final_report", {})
    if not final:
        if result.get("error"):
            st.error(f"Pipeline error: {result['error']}")
        return

    st.markdown("---")
    section_header("Final Quality Report")

    # Key metrics
    c1, c2, c3, c4 = st.columns(4)
    risk = final.get("risk_level", "Unknown")
    risk_colors = {"Normal": "green", "Warning": "amber", "Critical": "red"}
    c1.markdown(f"""<div class="metric-card">
        <div class="label">Quality Health</div>
        <div class="value {risk_colors.get(final.get('quality_health',''), 'blue')}">{final.get('quality_health','?')}</div>
    </div>""", unsafe_allow_html=True)
    c2.markdown(f"""<div class="metric-card">
        <div class="label">Quality Score</div>
        <div class="value">{final.get('quality_score', 0)}</div>
    </div>""", unsafe_allow_html=True)
    c3.markdown(f"""<div class="metric-card">
        <div class="label">Defect Probability</div>
        <div class="value {risk_colors.get(risk,'blue')}">{final.get('defect_probability', 0):.1%}</div>
    </div>""", unsafe_allow_html=True)
    c4.markdown(f"""<div class="metric-card">
        <div class="label">Active Alerts</div>
        <div class="value {'red' if final.get('active_alerts',0)>0 else 'green'}">{final.get('active_alerts',0)}</div>
    </div>""", unsafe_allow_html=True)

    # Executive summary
    if final.get("executive_summary"):
        st.markdown(f"""
        <div class="info-box">
        📋 <strong>Executive Summary</strong><br/><br/>
        {final['executive_summary']}
        </div>""", unsafe_allow_html=True)

    # Tabs for sections
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Analysis", "⚙️ Corrective Actions", "🔧 Maintenance", "📊 Raw JSON"])

    with tab1:
        if final.get("analysis_summary"):
            st.markdown(f"**Quality Analysis:** {final['analysis_summary']}")
        if final.get("prediction_explanation"):
            st.markdown(f"**Defect Prediction:** {final['prediction_explanation']}")
        if final.get("top_risks"):
            st.markdown("**Top Risks:**")
            for risk_item in final["top_risks"]:
                st.markdown(f"- {risk_item}")
        if final.get("root_causes"):
            st.markdown("**Root Causes:**")
            for rc in final["root_causes"]:
                conf = rc.get("confidence", "?")
                color = "#f85149" if conf == "High" else "#d29922" if conf == "Medium" else "#8b949e"
                st.markdown(f"""
                <div style="border-left:3px solid {color}; padding-left:10px; margin:5px 0;">
                <strong>{rc.get('cause','')}</strong><br/>
                <span style="color:#8b949e;">Evidence: {rc.get('evidence','')}</span>
                </div>""", unsafe_allow_html=True)

    with tab2:
        actions = final.get("corrective_actions", [])
        if actions:
            for action in actions:
                priority = action.get("priority", "Low")
                p_color = {"Urgent": "#f85149", "High": "#d29922", "Medium": "#58a6ff"}.get(priority, "#8b949e")
                st.markdown(f"""
                <div class="metric-card" style="text-align:left; margin:5px 0;">
                    <span style="background:{p_color}22; color:{p_color}; padding:2px 8px; border-radius:4px; font-size:0.75rem;">{priority}</span>
                    <strong style="display:block; margin-top:5px;">{action.get('action','')}</strong>
                    <span style="color:#8b949e; font-size:0.85rem;">
                        Parameter: {action.get('parameter','')} → Target: {action.get('target_value','')}
                    </span>
                </div>""", unsafe_allow_html=True)
        else:
            st.success("No corrective actions needed — production is running optimally!")

        opts = final.get("parameter_optimizations", [])
        if opts:
            st.markdown("**Parameter Optimizations:**")
            for o in opts:
                st.markdown(f"- **{o.get('parameter','')}**: {o.get('current','')} → `{o.get('recommended','')}` _{o.get('reason','')}_")

    with tab3:
        maintenance = final.get("preventive_maintenance", [])
        if maintenance:
            for m in maintenance:
                urgency = m.get("urgency", "?")
                u_color = "#f85149" if "Immediate" in urgency else "#d29922" if "24h" in urgency else "#3fb950"
                st.markdown(f"""
                <div class="warn-box">
                    🔧 <strong>{m.get('recommendation','')}</strong><br/>
                    Machine: {m.get('machine','')} | Urgency: <span style="color:{u_color};">{urgency}</span>
                </div>""", unsafe_allow_html=True)
        else:
            st.success("No immediate maintenance recommendations.")

    with tab4:
        st.json(result)
