"""
QualityGuard AI - Flask Application Factory
"""
import logging
import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from backend.config import Config
from backend.models import db
from backend.routes import dashboard_bp, prediction_bp, assistant_bp, reports_bp

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def create_app(config: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config)
    config.ensure_directories()

    # CORS — allow Streamlit dashboard on port 8501
    CORS(app, origins=["http://localhost:8501", "http://127.0.0.1:8501",
                        "http://localhost:3000"])

    # Database
    db.init_app(app)
    with app.app_context():
        db.create_all()
        _seed_machines()
        _seed_demo_data_once()

    # Register blueprints
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(assistant_bp)
    app.register_blueprint(reports_bp)

    # Serve HTML/JS/CSS frontend
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")

    @app.route("/")
    def serve_index():
        return send_from_directory(frontend_dir, "index.html")

    @app.route("/<path:filename>")
    def serve_frontend(filename):
        return send_from_directory(frontend_dir, filename)

    logger.info("QualityGuard AI Flask app ready")
    return app


def _seed_demo_data_once():
    """Auto-seed demo data on first run (only if DB is empty)."""
    from backend.models.db_models import ProductionBatch
    if ProductionBatch.query.count() == 0:
        try:
            from backend.database.seed_demo_data import seed_all
            # Pass None so it uses the current app context
            from flask import current_app
            seed_all(current_app._get_current_object())
        except Exception as e:
            logger.warning(f"Demo data seeding skipped: {e}")


def _seed_machines():
    """Seed sample machines if DB is empty."""
    from backend.models.db_models import Machine
    if Machine.query.count() == 0:
        from datetime import datetime, timedelta
        machines = [
            Machine(machine_id="M001", name="CNC Milling Machine",
                    type="CNC", location="Zone A", status="operational",
                    last_maintenance=datetime.utcnow() - timedelta(days=15),
                    next_maintenance=datetime.utcnow() + timedelta(days=15)),
            Machine(machine_id="M002", name="Hydraulic Press",
                    type="Press", location="Zone B", status="operational",
                    last_maintenance=datetime.utcnow() - timedelta(days=5),
                    next_maintenance=datetime.utcnow() + timedelta(days=25)),
            Machine(machine_id="M003", name="Conveyor System",
                    type="Conveyor", location="Zone C", status="operational",
                    last_maintenance=datetime.utcnow() - timedelta(days=30),
                    next_maintenance=datetime.utcnow() + timedelta(days=0)),
            Machine(machine_id="M004", name="Injection Molder",
                    type="Molder", location="Zone A", status="warning",
                    last_maintenance=datetime.utcnow() - timedelta(days=45),
                    next_maintenance=datetime.utcnow() - timedelta(days=15)),
            Machine(machine_id="M005", name="Assembly Robot",
                    type="Robot", location="Zone D", status="operational",
                    last_maintenance=datetime.utcnow() - timedelta(days=10),
                    next_maintenance=datetime.utcnow() + timedelta(days=20)),
        ]
        from backend.models import db as _db
        _db.session.add_all(machines)
        _db.session.commit()
        logger.info("Seeded 5 sample machines")
