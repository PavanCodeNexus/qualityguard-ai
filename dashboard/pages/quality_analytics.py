"""
Quality Analytics Page - Defect trends, machine comparison, risk distribution
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from dashboard.components.utils import api_get, inject_css, section_header


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">📈 Quality Analytics</h1>', unsafe_allow_html=True)

    analytics = api_get("/api/quality/analytics")
    if not analytics:
        st.warning("Could not load analytics. Ensure backend is running.")
        return

    # ── Defect Trend ────────────────────────────────────────────────────────
    section_header("Production Defect Rate Trend")
    trend = analytics.get("defect_trend", [])
    if trend:
        df = pd.DataFrame(trend)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["defect_rate"],
            name="Defect Rate %",
            line=dict(color="#f85149", width=2),
            fill="tozeroy",
            fillcolor="rgba(248,81,73,0.1)",
        ))
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["quality_score"],
            name="Quality Score",
            line=dict(color="#3fb950", width=2),
            yaxis="y2",
        ))
        fig.update_layout(
            paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
            font_color="#e6edf3", height=350,
            xaxis=dict(gridcolor="#21262d", title="Batch Date"),
            yaxis=dict(gridcolor="#21262d", title="Defect Rate (%)"),
            yaxis2=dict(title="Quality Score", overlaying="y", side="right",
                        gridcolor="#21262d"),
            legend=dict(bgcolor="#161b22"),
            margin=dict(l=20, r=20, t=10, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No production batch data yet. Create batches through the API or run the ML trainer.")

    col_left, col_right = st.columns(2)

    # ── Machine Defect Comparison ────────────────────────────────────────────
    with col_left:
        section_header("Machine-wise Defect Rate")
        machine_data = analytics.get("machine_analytics", [])
        if machine_data:
            df_m = pd.DataFrame(machine_data)
            df_m = df_m.sort_values("avg_defect_rate", ascending=True)
            fig2 = go.Figure(go.Bar(
                x=df_m["avg_defect_rate"],
                y=df_m["name"],
                orientation="h",
                marker=dict(
                    color=df_m["avg_defect_rate"],
                    colorscale=[[0, "#3fb950"], [0.5, "#d29922"], [1, "#f85149"]],
                    showscale=True,
                    colorbar=dict(tickfont=dict(color="#8b949e")),
                ),
                text=[f"{v:.1f}%" for v in df_m["avg_defect_rate"]],
                textposition="outside",
            ))
            fig2.update_layout(
                paper_bgcolor="#161b22", plot_bgcolor="#0d1117",
                font_color="#e6edf3", height=300,
                xaxis=dict(gridcolor="#21262d", title="Avg Defect Rate (%)"),
                yaxis=dict(gridcolor="#21262d"),
                margin=dict(l=10, r=10, t=10, b=20),
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No machine data available.")

    # ── Risk Distribution ────────────────────────────────────────────────────
    with col_right:
        section_header("Prediction Risk Distribution")
        risk_data = analytics.get("risk_distribution", [])
        if risk_data:
            df_r = pd.DataFrame(risk_data)
            color_map = {"Normal": "#3fb950", "Warning": "#d29922", "Critical": "#f85149", "Unknown": "#8b949e"}
            colors = [color_map.get(r, "#58a6ff") for r in df_r["risk_level"]]
            fig3 = go.Figure(go.Pie(
                labels=df_r["risk_level"],
                values=df_r["count"],
                marker=dict(colors=colors),
                textfont=dict(color="#e6edf3"),
                hole=0.45,
            ))
            fig3.update_layout(
                paper_bgcolor="#161b22", font_color="#e6edf3", height=300,
                legend=dict(bgcolor="#161b22"),
                margin=dict(l=20, r=20, t=20, b=20),
            )
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No prediction data yet.")

    # ── Parameter Deviation Heatmap ──────────────────────────────────────────
    section_header("Parameter Deviation Overview (Simulated Data)")
    sensor_data = api_get("/api/sensors/latest")
    if sensor_data:
        simulated = sensor_data.get("simulated", [])
        if simulated:
            params = ["temperature", "pressure", "vibration", "speed",
                      "humidity", "power_consumption", "cycle_time", "production_rate"]
            normal = {
                "temperature": (55, 92), "pressure": (1.5, 5.8),
                "vibration": (0.05, 3.2), "speed": (1050, 1950),
                "humidity": (22, 70), "power_consumption": (8, 32),
                "cycle_time": (6, 20), "production_rate": (70, 135),
            }
            rows, machine_names = [], []
            for r in simulated:
                machine_names.append(r.get("machine_id", "?"))
                row = []
                for p in params:
                    val = r.get(p, 0)
                    lo, hi = normal.get(p, (0, 1))
                    mid = (lo + hi) / 2
                    half = (hi - lo) / 2
                    deviation = max(0.0, (abs(val - mid) - half) / half)
                    row.append(round(deviation, 3))
                rows.append(row)

            fig4 = go.Figure(go.Heatmap(
                z=rows,
                x=[p.replace("_", " ").title() for p in params],
                y=machine_names,
                colorscale=[[0, "#1a4a2e"], [0.3, "#d29922"], [1, "#f85149"]],
                showscale=True,
                colorbar=dict(title="Deviation", tickfont=dict(color="#8b949e")),
            ))
            fig4.update_layout(
                paper_bgcolor="#161b22", plot_bgcolor="#161b22",
                font_color="#e6edf3", height=300,
                margin=dict(l=20, r=20, t=20, b=20),
            )
            st.plotly_chart(fig4, use_container_width=True)
