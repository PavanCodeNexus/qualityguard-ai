"""
Settings Page - Configuration viewer and ML model management
"""
import os
import streamlit as st
from dashboard.components.utils import api_get, api_post, inject_css, section_header, API_BASE


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">⚙️ Settings</h1>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🔧 Configuration", "🤖 ML Models", "🗄️ Database"])

    with tab1:
        section_header("API Configuration")
        health = api_get("/api/health")
        if health:
            st.success(f"✅ Backend connected: {health.get('service')} | {health.get('timestamp','')[:19]}")
        else:
            st.error("❌ Backend not reachable")

        st.markdown(f"**API Base URL:** `{API_BASE}`")
        st.markdown("""
        **Environment Variables** (set in `.env` file):
        ```
        GEMINI_API_KEY=your_key_here
        GEMINI_REASONING_MODEL=gemini-2.5-flash
        GEMINI_FAST_MODEL=gemini-2.5-flash
        FLASK_PORT=5000
        DATABASE_URL=sqlite:///qualityguard.db
        CHROMA_DB_PATH=./data/chroma_db
        ```
        """)

    with tab2:
        section_header("Train ML Models")
        st.markdown("""
        Machine learning models are trained on manufacturing sensor data.
        Training generates two models:
        - **Defect Predictor** (Random Forest + Calibration)
        - **Anomaly Detector** (Isolation Forest)
        """)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🏋️ Train on Synthetic Data", type="primary", use_container_width=True):
                with st.spinner("Training ML models on 5,000 synthetic samples … (may take 30-60s)"):
                    try:
                        import subprocess
                        import sys
                        result = subprocess.run(
                            [sys.executable, "-m", "backend.ml.train_models"],
                            capture_output=True, text=True, timeout=120,
                            cwd=os.path.join(os.path.dirname(__file__), "..", "..", ".."),
                        )
                        if result.returncode == 0:
                            st.success("✅ Models trained successfully!")
                            st.code(result.stdout[-1000:])
                        else:
                            st.error("Training failed:")
                            st.code(result.stderr[-1000:])
                    except Exception as e:
                        st.error(f"Training error: {e}")
        with col2:
            st.markdown("""
            Or train from terminal:
            ```bash
            cd qualityguard-ai
            python -m backend.ml.train_models
            # With custom CSV:
            python -m backend.ml.train_models data/datasets/my_data.csv
            ```
            """)

        # Check if models exist
        models_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "models")
        model_files = ["defect_predictor.joblib", "anomaly_detector.joblib",
                       "preprocessor_scaler.joblib"]
        section_header("Model Status")
        for f in model_files:
            path = os.path.join(models_dir, f)
            exists = os.path.exists(path)
            icon = "✅" if exists else "❌"
            st.markdown(f"{icon} `{f}`")

    with tab3:
        section_header("Database Status")
        summary = api_get("/api/dashboard/summary")
        if summary:
            prod = summary.get("production", {})
            st.markdown(f"""
            | Table | Count |
            |---|---|
            | Production Batches | {prod.get('total_batches', 0)} |
            | Total Units | {prod.get('total_units', 0):,} |
            | Active Alerts | {summary.get('alerts', {}).get('active', 0)} |
            | Machines | {summary.get('machines', {}).get('total', 0)} |
            """)
        else:
            st.warning("Could not load database stats.")
