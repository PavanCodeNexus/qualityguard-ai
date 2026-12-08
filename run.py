"""
QualityGuard AI - Application Entry Point
Run: python run.py
"""
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import create_app
from backend.config import Config

app = create_app()

if __name__ == "__main__":
    port = Config.PORT
    debug = Config.DEBUG
    print(f"""
╔══════════════════════════════════════════════════════╗
║          QualityGuard AI — Backend Server            ║
╠══════════════════════════════════════════════════════╣
║  Flask API  : http://localhost:{port}                   ║
║  Dashboard  : streamlit run dashboard/app.py         ║
║  Health     : http://localhost:{port}/api/health        ║
╚══════════════════════════════════════════════════════╝
""")
    app.run(host="0.0.0.0", port=port, debug=debug)
