"""
QualityGuard AI - Demo Data Seeder
Populates the database with realistic fake production data for demonstration.
Run: python -m backend.database.seed_demo_data
"""
import sys
import os
import random
import json
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np

random.seed(42)
np.random.seed(42)


def seed_all(app=None):
    """Seed all demo data. Pass a Flask app or let this create one."""
    if app is None:
        from backend.app import create_app
        app = create_app()

    with app.app_context():
        from backend.models import (
            db, Machine, ProductionBatch, SensorReading,
            QualityInspection, DefectPrediction, AnomalyAlert,
            AIRecommendation, AgentExecutionLog,
        )

        print("[Seeder] Starting demo data seed...")

        # ── 1. Machines (already seeded by app, update statuses) ──────────────
        machines = Machine.query.all()
        if not machines:
            print("[Seeder] No machines found. Run the app first to auto-seed machines.")
            return
        print(f"[Seeder] Found {len(machines)} machines")

        # ── 2. Production Batches ─────────────────────────────────────────────
        if ProductionBatch.query.count() == 0:
            batches = _make_batches(machines)
            db.session.add_all(batches)
            db.session.commit()
            print(f"[Seeder] Added {len(batches)} production batches")
        else:
            print("[Seeder] Production batches already exist, skipping")
            batches = ProductionBatch.query.all()

        # ── 3. Sensor Readings ────────────────────────────────────────────────
        if SensorReading.query.count() == 0:
            readings = _make_sensor_readings(machines, batches)
            db.session.bulk_save_objects(readings)
            db.session.commit()
            print(f"[Seeder] Added {len(readings)} sensor readings")
        else:
            print("[Seeder] Sensor readings already exist, skipping")

        # ── 4. Quality Inspections ────────────────────────────────────────────
        if QualityInspection.query.count() == 0:
            inspections = _make_inspections(batches)
            db.session.add_all(inspections)
            db.session.commit()
            print(f"[Seeder] Added {len(inspections)} quality inspections")

        # ── 5. Defect Predictions ─────────────────────────────────────────────
        if DefectPrediction.query.count() == 0:
            predictions = _make_predictions(machines, batches)
            db.session.add_all(predictions)
            db.session.commit()
            print(f"[Seeder] Added {len(predictions)} defect predictions")

        # ── 6. Anomaly Alerts ─────────────────────────────────────────────────
        if AnomalyAlert.query.count() == 0:
            alerts = _make_alerts(machines)
            db.session.add_all(alerts)
            db.session.commit()
            print(f"[Seeder] Added {len(alerts)} anomaly alerts")

        # ── 7. AI Recommendations ─────────────────────────────────────────────
        if AIRecommendation.query.count() == 0:
            recs = _make_recommendations(machines, batches)
            db.session.add_all(recs)
            db.session.commit()
            print(f"[Seeder] Added {len(recs)} AI recommendations")

        # ── 8. Agent Execution Logs ───────────────────────────────────────────
        if AgentExecutionLog.query.count() == 0:
            logs = _make_agent_logs()
            db.session.add_all(logs)
            db.session.commit()
            print(f"[Seeder] Added {len(logs)} agent execution logs")

        print("\n[Seeder] Demo data seeded successfully!")
        _print_summary(db, ProductionBatch, SensorReading, DefectPrediction, AnomalyAlert)


# ── Helpers ──────────────────────────────────────────────────────────────────

PRODUCT_TYPES = ["Gear Assembly", "Valve Body", "Bearing Housing", "Shaft Coupling", "Pump Impeller"]
INSPECTORS    = ["John Smith", "Maria Garcia", "Wei Chen", "Priya Patel", "Alex Johnson"]
DEFECT_TYPES  = ["Surface Crack", "Dimensional Deviation", "Surface Roughness", "Porosity", "Misalignment"]


def _rand_dt(days_ago_max=30, days_ago_min=0):
    delta = random.randint(days_ago_min * 1440, days_ago_max * 1440)
    return datetime.utcnow() - timedelta(minutes=delta)


def _make_batches(machines):
    batches = []
    for i in range(1, 61):  # 60 batches over 30 days
        machine = random.choice(machines)
        total   = random.randint(200, 1200)
        defect_rate = random.uniform(0.5, 8.0) if random.random() > 0.3 else random.uniform(8.0, 20.0)
        defective = int(total * defect_rate / 100)
        good      = total - defective
        quality   = round(100 - defect_rate * 1.5 + random.uniform(-2, 2), 1)
        quality   = max(60.0, min(100.0, quality))
        start = _rand_dt(30, 1)
        end   = start + timedelta(hours=random.randint(2, 10))
        batches.append(ProductionBatch(
            batch_id        = f"BATCH-{2024}-{i:04d}",
            machine_id      = machine.id,
            product_type    = random.choice(PRODUCT_TYPES),
            total_units     = total,
            good_units      = good,
            defective_units = defective,
            defect_rate     = round(defect_rate, 2),
            quality_score   = quality,
            status          = random.choice(["completed", "completed", "completed", "in_progress", "failed"]),
            start_time      = start,
            end_time        = end,
        ))
    return batches


def _make_sensor_readings(machines, batches):
    readings = []
    for machine in machines:
        machine_batches = [b for b in batches if b.machine_id == machine.id]
        for j in range(48):  # 48 readings per machine = 4-hour intervals over 8 days
            stress = random.uniform(0.0, 0.5) if j % 8 != 0 else random.uniform(0.4, 0.9)
            ts = datetime.utcnow() - timedelta(hours=(48 - j) * 4)
            batch = random.choice(machine_batches) if machine_batches else None
            readings.append(SensorReading(
                machine_id        = machine.id,
                batch_id          = batch.id if batch else None,
                temperature       = round(72 + stress * 25 + np.random.normal(0, 1.5), 2),
                pressure          = round(3.5 + stress * 2.5 + np.random.normal(0, 0.15), 2),
                vibration         = round(0.6 + stress * 3.5 + np.random.normal(0, 0.08), 3),
                speed             = round(1500 - stress * 600 + np.random.normal(0, 20), 1),
                humidity          = round(45 + stress * 25 + np.random.normal(0, 1), 2),
                power_consumption = round(15 + stress * 20 + np.random.normal(0, 0.5), 2),
                cycle_time        = round(10 + stress * 12 + np.random.normal(0, 0.3), 2),
                production_rate   = round(110 - stress * 45 + np.random.normal(0, 1), 2),
                timestamp         = ts,
                is_simulated      = True,
            ))
    return readings


def _make_inspections(batches):
    inspections = []
    for batch in random.sample(batches, min(40, len(batches))):
        result     = random.choices(["pass", "pass", "pass", "fail", "conditional"], weights=[50,20,15,10,5])[0]
        d_types    = random.sample(DEFECT_TYPES, random.randint(0, 2)) if result != "pass" else []
        inspections.append(QualityInspection(
            batch_id        = batch.id,
            inspector       = random.choice(INSPECTORS),
            inspection_type = random.choice(["visual", "dimensional", "functional"]),
            result          = result,
            defect_types    = json.dumps(d_types),
            notes           = random.choice([
                "Within tolerance limits.", "Minor surface imperfection noted.",
                "Recommend re-inspection after adjustment.", "Approved for shipment.",
                "Rework required on 3 units.", "", "",
            ]),
            timestamp       = _rand_dt(28),
        ))
    return inspections


def _make_predictions(machines, batches):
    predictions = []
    risk_probs = {
        "Normal":   (0.02, 0.34),
        "Warning":  (0.35, 0.64),
        "Critical": (0.65, 0.98),
    }
    for i in range(50):
        machine = random.choice(machines)
        batch   = random.choice(batches)
        risk    = random.choices(["Normal","Warning","Critical"], weights=[55,30,15])[0]
        lo, hi  = risk_probs[risk]
        prob    = round(random.uniform(lo, hi), 4)
        fi      = {p: round(random.uniform(0.03, 0.25), 4)
                   for p in ["temperature","vibration","pressure","speed","humidity"]}
        # normalise importance to sum ~1
        total_fi = sum(fi.values())
        fi = {k: round(v/total_fi, 4) for k, v in fi.items()}
        predictions.append(DefectPrediction(
            machine_id          = machine.id,
            batch_id            = batch.id,
            defect_probability  = prob,
            risk_level          = risk,
            confidence_score    = round(random.uniform(0.75, 0.99), 4),
            feature_importance  = json.dumps(fi),
            model_version       = "1.0.0",
            input_parameters    = json.dumps({"temperature": 72, "pressure": 3.5}),
            explanation         = _fake_explanation(risk, prob),
            timestamp           = _rand_dt(25),
        ))
    return predictions


def _fake_explanation(risk, prob):
    if risk == "Normal":
        return (f"All sensor parameters are within normal operating ranges. "
                f"Defect probability is low at {prob:.1%}. No corrective action required.")
    elif risk == "Warning":
        return (f"Elevated vibration and temperature readings detected. "
                f"Defect probability at {prob:.1%} warrants monitoring. "
                f"Consider reducing production speed by 10%.")
    else:
        return (f"Critical deviations in multiple parameters. "
                f"Defect probability is high at {prob:.1%}. "
                f"Recommend immediate inspection and machine recalibration.")


def _make_alerts(machines):
    alerts = []
    alert_configs = [
        ("temperature",       95.4,  "55 – 92",   "high",     "Temperature exceeded normal range"),
        ("vibration",         3.85,  "0.05 – 3.2","critical", "Vibration critically high — bearing wear suspected"),
        ("pressure",          6.2,   "1.5 – 5.8", "high",     "Hydraulic pressure above safe limit"),
        ("speed",             980.0, "1050 – 1950","medium",  "Spindle speed below minimum threshold"),
        ("humidity",          72.5,  "22 – 70",   "medium",   "Humidity above recommended range"),
        ("power_consumption", 34.5,  "8 – 32",    "high",     "Power consumption spike detected"),
        ("temperature",       52.1,  "55 – 92",   "low",      "Temperature slightly below minimum"),
        ("vibration",         0.03,  "0.05 – 3.2","low",      "Vibration below minimum — sensor check recommended"),
        ("production_rate",   62.0,  "70 – 135",  "medium",   "Production rate dropped below threshold"),
        ("cycle_time",        22.5,  "6 – 20",    "high",     "Cycle time extended — process degradation"),
    ]
    for i, (param, val, expected, severity, desc) in enumerate(alert_configs):
        machine = machines[i % len(machines)]
        alerts.append(AnomalyAlert(
            machine_id    = machine.id,
            alert_type    = "threshold_breach",
            severity      = severity,
            parameter     = param,
            actual_value  = val,
            expected_range= expected,
            description   = desc,
            is_resolved   = random.choice([True, True, False]),
            resolved_at   = _rand_dt(5) if random.random() > 0.4 else None,
            timestamp     = _rand_dt(20),
        ))
    return alerts


def _make_recommendations(machines, batches):
    recs = []
    data = [
        ("corrective", "high",   "Reduce Vibration on CNC Milling Machine",
         "Bearing wear detected on spindle.",
         ["Inspect and replace spindle bearings", "Re-balance rotating components", "Reduce feed rate by 15%"],
         "Expected 60% reduction in vibration-related defects."),
        ("preventive", "medium", "Schedule Hydraulic Press Maintenance",
         "Hydraulic seal approaching end-of-life based on pressure trends.",
         ["Replace hydraulic seals", "Flush hydraulic fluid", "Recalibrate pressure relief valve"],
         "Prevent unplanned downtime and pressure-related defects."),
        ("optimization","low",   "Optimize Injection Molder Temperature Profile",
         "Temperature variance causing surface finish inconsistencies.",
         ["Adjust barrel temperature to 82°C", "Increase cooling time by 2s", "Review mold venting"],
         "Projected 25% improvement in surface finish quality."),
        ("corrective", "urgent", "Emergency Conveyor Belt Inspection",
         "Multiple anomalies detected — belt tension and motor current irregular.",
         ["Stop conveyor immediately", "Inspect belt tension and alignment", "Check motor bearings"],
         "Prevent catastrophic failure and product damage."),
        ("preventive", "medium", "Assembly Robot Calibration Due",
         "Robot joint encoder drift detected over past 48 hours.",
         ["Run calibration routine", "Check joint lubrication", "Verify end-effector alignment"],
         "Maintain assembly precision within ±0.05mm tolerance."),
    ]
    for i, (rtype, priority, title, root, actions, improvement) in enumerate(data):
        machine = machines[i % len(machines)]
        batch   = batches[i % len(batches)]
        recs.append(AIRecommendation(
            machine_id          = machine.id,
            batch_id            = batch.id,
            recommendation_type = rtype,
            priority            = priority,
            title               = title,
            description         = f"AI analysis identified: {root}",
            root_cause          = root,
            corrective_actions  = json.dumps(actions),
            expected_improvement= improvement,
            is_implemented      = random.choice([True, False, False]),
            timestamp           = _rand_dt(15),
        ))
    return recs


def _make_agent_logs():
    logs = []
    agents = ["ProcessMonitoringAgent", "QualityAnalysisAgent", "DefectPredictionAgent", "ProcessOptimizationAgent"]
    for i in range(20):
        agent = random.choice(agents)
        success = random.random() > 0.05
        logs.append(AgentExecutionLog(
            agent_name       = agent,
            task_type        = "monitor" if "Monitor" in agent else "predict" if "Predict" in agent else "analyse",
            status           = "success" if success else "error",
            error_message    = None if success else "Gemini API timeout",
            execution_time_ms= random.randint(120, 4500),
            model_used       = "gemini-2.0-flash",
            tokens_used      = random.randint(300, 2000),
            timestamp        = _rand_dt(10),
        ))
    return logs


def _print_summary(db, ProductionBatch, SensorReading, DefectPrediction, AnomalyAlert):
    total   = db.session.query(db.func.sum(ProductionBatch.total_units)).scalar() or 0
    defects = db.session.query(db.func.sum(ProductionBatch.defective_units)).scalar() or 0
    print(f"\n  Production Batches : {ProductionBatch.query.count()}")
    print(f"  Total Units        : {total:,}")
    print(f"  Defective Units    : {defects:,}")
    print(f"  Defect Rate        : {defects/total*100:.1f}%" if total else "  Defect Rate        : 0%")
    print(f"  Sensor Readings    : {SensorReading.query.count()}")
    print(f"  Predictions        : {DefectPrediction.query.count()}")
    print(f"  Active Alerts      : {AnomalyAlert.query.filter_by(is_resolved=False).count()}")


# ── Init file ─────────────────────────────────────────────────────────────────
# Make ProductionBatch importable from db_models in this file
from backend.models.db_models import (  # noqa: E402
    ProductionBatch, SensorReading, QualityInspection,
    DefectPrediction, AnomalyAlert, AIRecommendation, AgentExecutionLog,
)


if __name__ == "__main__":
    seed_all()
