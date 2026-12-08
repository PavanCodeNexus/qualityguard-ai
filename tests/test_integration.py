"""
QualityGuard AI - Integration Test Suite
Run: python tests/test_integration.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import threading
import time
import json
import requests

PASS = []
FAIL = []
BASE = "http://localhost:5097"


def test(name: str, condition: bool, detail: str = ""):
    if condition:
        PASS.append(name)
        print(f"  [PASS] {name}")
    else:
        FAIL.append(name)
        print(f"  [FAIL] {name} — {detail}")


def run_all_tests():
    from backend.app import create_app
    app = create_app()

    def run_server():
        app.run(port=5097, debug=False, use_reloader=False, threaded=True)

    t = threading.Thread(target=run_server, daemon=True)
    t.start()
    time.sleep(2)

    print("\n========== QualityGuard AI Integration Tests ==========\n")

    # ── 1. Health Check ──────────────────────────────────────────────────
    print("1. Health & Connectivity")
    r = requests.get(f"{BASE}/api/health", timeout=5)
    test("Health endpoint returns 200", r.status_code == 200)
    d = r.json()
    test("Health response has status=ok", d.get("status") == "ok")

    # ── 2. Dashboard Summary ─────────────────────────────────────────────
    print("\n2. Dashboard Summary")
    r = requests.get(f"{BASE}/api/dashboard/summary", timeout=5)
    test("Summary returns 200", r.status_code == 200)
    d = r.json()
    test("Summary has production key", "production" in d)
    test("Summary has machines key", "machines" in d)

    # ── 3. Machine Data ──────────────────────────────────────────────────
    print("\n3. Machine Data")
    r = requests.get(f"{BASE}/api/machines", timeout=5)
    test("Machines returns 200", r.status_code == 200)
    machines = r.json()
    test("5 machines seeded", len(machines) == 5)
    test("Machine has machine_id field", all("machine_id" in m for m in machines))

    # ── 4. Sensor Data ───────────────────────────────────────────────────
    print("\n4. Sensor Data")
    r = requests.get(f"{BASE}/api/sensors/latest", timeout=5)
    test("Sensors returns 200", r.status_code == 200)
    d = r.json()
    test("5 simulated machine readings", len(d.get("simulated", [])) == 5)
    test("Readings labelled as simulated", all(s.get("is_simulated") for s in d.get("simulated", [])))

    r = requests.get(f"{BASE}/api/sensors/timeseries/M001", timeout=10)
    test("Time series returns 200", r.status_code == 200)
    ts = r.json()
    test("Time series has data", len(ts.get("series", [])) > 0)

    # ── 5. ML Prediction (Normal Conditions) ─────────────────────────────
    print("\n5. ML Prediction — Normal Conditions")
    r = requests.post(f"{BASE}/api/predictions", json={
        "machine_id": "M001",
        "sensor_params": {
            "temperature": 72.0, "pressure": 3.5, "vibration": 0.8,
            "speed": 1500, "humidity": 45, "power_consumption": 15,
            "cycle_time": 10, "production_rate": 110
        }
    }, timeout=15)
    test("Prediction returns 200", r.status_code == 200)
    p = r.json()
    test("Prediction has risk_level", "risk_level" in p)
    test("Prediction has defect_probability", "defect_probability" in p)
    test("Models loaded (not heuristic)", p.get("models_available", False))
    test("Normal conditions → Normal risk", p.get("risk_level") == "Normal",
         f"Got {p.get('risk_level')}")
    test("Normal defect prob < 0.35", p.get("defect_probability", 1.0) < 0.35,
         f"Got {p.get('defect_probability')}")

    # ── 6. ML Prediction (Critical Conditions) ───────────────────────────
    print("\n6. ML Prediction — Critical Conditions")
    r = requests.post(f"{BASE}/api/predictions", json={
        "machine_id": "M001",
        "sensor_params": {
            "temperature": 110.0, "pressure": 7.5, "vibration": 5.5,
            "speed": 700, "humidity": 85, "power_consumption": 45,
            "cycle_time": 28, "production_rate": 50
        }
    }, timeout=15)
    test("Critical prediction returns 200", r.status_code == 200)
    p = r.json()
    test("Critical conditions → Warning or Critical",
         p.get("risk_level") in ("Warning", "Critical"),
         f"Got {p.get('risk_level')}")
    test("Feature importance populated", len(p.get("feature_importance", {})) > 0)

    # ── 7. Anomaly Detection ──────────────────────────────────────────────
    print("\n7. Anomaly Detection")
    r = requests.post(f"{BASE}/api/anomalies/detect", json={
        "readings": [{
            "machine_id": "M002",
            "temperature": 115.0, "pressure": 7.8, "vibration": 6.0,
            "speed": 600, "humidity": 90, "power_consumption": 50,
            "cycle_time": 30, "production_rate": 45
        }]
    }, timeout=15)
    test("Anomaly detection returns 200", r.status_code == 200)
    a = r.json()
    test("Anomalies detected > 0", a.get("total_alerts", 0) > 0,
         f"Got {a.get('total_alerts')}")
    test("Critical alerts found", a.get("critical_count", 0) > 0)

    # ── 8. Missing fields validation ─────────────────────────────────────
    print("\n8. Input Validation")
    r = requests.post(f"{BASE}/api/predictions", json={
        "machine_id": "M001",
        "sensor_params": {"temperature": 72.0}  # missing fields
    }, timeout=5)
    test("Missing fields returns 400", r.status_code == 400)

    r = requests.post(f"{BASE}/api/assistant/chat", json={}, timeout=5)
    test("Empty chat message returns 400", r.status_code == 400)

    # ── 9. Quality Analytics ──────────────────────────────────────────────
    print("\n9. Quality Analytics")
    r = requests.get(f"{BASE}/api/quality/analytics", timeout=5)
    test("Analytics returns 200", r.status_code == 200)
    d = r.json()
    test("Analytics has machine_analytics", "machine_analytics" in d)

    # ── 10. Alerts ────────────────────────────────────────────────────────
    print("\n10. Alerts Endpoint")
    r = requests.get(f"{BASE}/api/alerts", timeout=5)
    test("Alerts returns 200", r.status_code == 200)

    # ── Results ──────────────────────────────────────────────────────────
    print(f"\n========== Results ==========")
    print(f"  PASSED: {len(PASS)}")
    print(f"  FAILED: {len(FAIL)}")
    if FAIL:
        print(f"\nFailed tests:")
        for f in FAIL:
            print(f"  - {f}")
    print("=" * 30)
    return len(FAIL) == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
