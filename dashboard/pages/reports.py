"""
Reports Page - Generate and download PDF/CSV reports
"""
import streamlit as st
import requests
from dashboard.components.utils import api_get, inject_css, section_header, API_BASE


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">📋 Reports & Analytics</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#8b949e;">Generate downloadable production quality reports</p>',
                unsafe_allow_html=True)

    section_header("Generate Report")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div style="font-size:2rem;">📊</div>
            <div class="label">CSV Report</div>
            <div style="font-size:0.85rem; color:#8b949e; margin:8px 0;">
                Production batches, defect predictions, anomaly alerts
            </div>
        </div>""", unsafe_allow_html=True)
        if st.button("⬇ Download CSV Report", use_container_width=True):
            with st.spinner("Generating CSV …"):
                try:
                    r = requests.post(f"{API_BASE}/api/reports/generate/csv",
                                      json={"limit": 100}, timeout=30)
                    r.raise_for_status()
                    st.download_button(
                        label="💾 Save CSV",
                        data=r.content,
                        file_name="qualityguard_report.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )
                except Exception as e:
                    st.error(f"CSV generation failed: {e}")

    with col2:
        st.markdown("""
        <div class="metric-card">
            <div style="font-size:2rem;">📄</div>
            <div class="label">PDF Report</div>
            <div style="font-size:0.85rem; color:#8b949e; margin:8px 0;">
                Executive summary, predictions, AI recommendations
            </div>
        </div>""", unsafe_allow_html=True)
        if st.button("⬇ Download PDF Report", use_container_width=True):
            with st.spinner("Generating PDF …"):
                try:
                    r = requests.post(f"{API_BASE}/api/reports/generate/pdf",
                                      json={}, timeout=60)
                    r.raise_for_status()
                    st.download_button(
                        label="💾 Save PDF",
                        data=r.content,
                        file_name="qualityguard_report.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
                except Exception as e:
                    st.error(f"PDF generation failed: {e}")

    # Existing reports
    section_header("Previously Generated Reports")
    reports = api_get("/api/reports")
    if reports:
        if reports:
            for rep in sorted(reports, key=lambda x: x.get("created", ""), reverse=True):
                col_a, col_b, col_c = st.columns([4, 2, 2])
                col_a.write(f"📁 {rep.get('filename', 'unknown')}")
                size_kb = rep.get("size", 0) / 1024
                col_b.write(f"{size_kb:.1f} KB")
                col_c.write(rep.get("created", "")[:10])
        else:
            st.info("No reports generated yet.")
    else:
        st.info("No reports yet. Generate one above.")
