"""
QualityGuard AI - SQLAlchemy Database Models
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="operator")  # admin, engineer, operator
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }


class Machine(db.Model):
    __tablename__ = "machines"
    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50))
    location = db.Column(db.String(100))
    status = db.Column(db.String(20), default="operational")  # operational, warning, critical, offline
    last_maintenance = db.Column(db.DateTime)
    next_maintenance = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sensor_readings = db.relationship("SensorReading", backref="machine", lazy="dynamic")
    production_batches = db.relationship("ProductionBatch", backref="machine", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "machine_id": self.machine_id,
            "name": self.name,
            "type": self.type,
            "location": self.location,
            "status": self.status,
            "last_maintenance": self.last_maintenance.isoformat() if self.last_maintenance else None,
            "next_maintenance": self.next_maintenance.isoformat() if self.next_maintenance else None,
        }


class ProductionBatch(db.Model):
    __tablename__ = "production_batches"
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.String(50), unique=True, nullable=False)
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"), nullable=False)
    product_type = db.Column(db.String(100))
    total_units = db.Column(db.Integer, default=0)
    good_units = db.Column(db.Integer, default=0)
    defective_units = db.Column(db.Integer, default=0)
    defect_rate = db.Column(db.Float, default=0.0)
    quality_score = db.Column(db.Float, default=100.0)
    status = db.Column(db.String(20), default="in_progress")  # in_progress, completed, failed
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "machine_id": self.machine_id,
            "product_type": self.product_type,
            "total_units": self.total_units,
            "good_units": self.good_units,
            "defective_units": self.defective_units,
            "defect_rate": self.defect_rate,
            "quality_score": self.quality_score,
            "status": self.status,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
        }


class SensorReading(db.Model):
    __tablename__ = "sensor_readings"
    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey("production_batches.id"))
    temperature = db.Column(db.Float)       # °C
    pressure = db.Column(db.Float)          # bar
    vibration = db.Column(db.Float)         # mm/s
    speed = db.Column(db.Float)             # RPM
    humidity = db.Column(db.Float)          # %
    power_consumption = db.Column(db.Float) # kW
    cycle_time = db.Column(db.Float)        # seconds
    production_rate = db.Column(db.Float)   # units/hour
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    is_simulated = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "machine_id": self.machine_id,
            "batch_id": self.batch_id,
            "temperature": self.temperature,
            "pressure": self.pressure,
            "vibration": self.vibration,
            "speed": self.speed,
            "humidity": self.humidity,
            "power_consumption": self.power_consumption,
            "cycle_time": self.cycle_time,
            "production_rate": self.production_rate,
            "timestamp": self.timestamp.isoformat(),
            "is_simulated": self.is_simulated,
        }


class QualityInspection(db.Model):
    __tablename__ = "quality_inspections"
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("production_batches.id"), nullable=False)
    inspector = db.Column(db.String(100))
    inspection_type = db.Column(db.String(50))  # visual, dimensional, functional
    result = db.Column(db.String(20))            # pass, fail, conditional
    defect_types = db.Column(db.Text)            # JSON list
    notes = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "inspector": self.inspector,
            "inspection_type": self.inspection_type,
            "result": self.result,
            "defect_types": self.defect_types,
            "notes": self.notes,
            "timestamp": self.timestamp.isoformat(),
        }


class DefectPrediction(db.Model):
    __tablename__ = "defect_predictions"
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("production_batches.id"))
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"))
    defect_probability = db.Column(db.Float, nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)  # Normal, Warning, Critical
    predicted_defect_types = db.Column(db.Text)             # JSON
    confidence_score = db.Column(db.Float)
    feature_importance = db.Column(db.Text)                 # JSON
    model_version = db.Column(db.String(50))
    input_parameters = db.Column(db.Text)                   # JSON snapshot of sensor readings
    explanation = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "machine_id": self.machine_id,
            "defect_probability": self.defect_probability,
            "risk_level": self.risk_level,
            "predicted_defect_types": self.predicted_defect_types,
            "confidence_score": self.confidence_score,
            "feature_importance": self.feature_importance,
            "model_version": self.model_version,
            "input_parameters": self.input_parameters,
            "explanation": self.explanation,
            "timestamp": self.timestamp.isoformat(),
        }


class AnomalyAlert(db.Model):
    __tablename__ = "anomaly_alerts"
    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"))
    alert_type = db.Column(db.String(50))   # sensor_anomaly, pattern_deviation, threshold_breach
    severity = db.Column(db.String(20))     # low, medium, high, critical
    parameter = db.Column(db.String(50))    # which sensor/parameter triggered it
    actual_value = db.Column(db.Float)
    expected_range = db.Column(db.String(50))
    description = db.Column(db.Text)
    is_resolved = db.Column(db.Boolean, default=False)
    resolved_at = db.Column(db.DateTime)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "machine_id": self.machine_id,
            "alert_type": self.alert_type,
            "severity": self.severity,
            "parameter": self.parameter,
            "actual_value": self.actual_value,
            "expected_range": self.expected_range,
            "description": self.description,
            "is_resolved": self.is_resolved,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "timestamp": self.timestamp.isoformat(),
        }


class AIRecommendation(db.Model):
    __tablename__ = "ai_recommendations"
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey("production_batches.id"))
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"))
    recommendation_type = db.Column(db.String(50))  # corrective, preventive, optimization
    priority = db.Column(db.String(20))             # low, medium, high, urgent
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    root_cause = db.Column(db.Text)
    corrective_actions = db.Column(db.Text)         # JSON list
    expected_improvement = db.Column(db.Text)
    is_implemented = db.Column(db.Boolean, default=False)
    implemented_at = db.Column(db.DateTime)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "batch_id": self.batch_id,
            "machine_id": self.machine_id,
            "recommendation_type": self.recommendation_type,
            "priority": self.priority,
            "title": self.title,
            "description": self.description,
            "root_cause": self.root_cause,
            "corrective_actions": self.corrective_actions,
            "expected_improvement": self.expected_improvement,
            "is_implemented": self.is_implemented,
            "timestamp": self.timestamp.isoformat(),
        }


class AgentExecutionLog(db.Model):
    __tablename__ = "agent_execution_logs"
    id = db.Column(db.Integer, primary_key=True)
    agent_name = db.Column(db.String(100), nullable=False)
    task_type = db.Column(db.String(100))
    input_data = db.Column(db.Text)    # JSON
    output_data = db.Column(db.Text)   # JSON
    status = db.Column(db.String(20))  # success, error, partial
    error_message = db.Column(db.Text)
    execution_time_ms = db.Column(db.Integer)
    model_used = db.Column(db.String(100))
    tokens_used = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "agent_name": self.agent_name,
            "task_type": self.task_type,
            "status": self.status,
            "error_message": self.error_message,
            "execution_time_ms": self.execution_time_ms,
            "model_used": self.model_used,
            "tokens_used": self.tokens_used,
            "timestamp": self.timestamp.isoformat(),
        }


class UploadedDocument(db.Model):
    __tablename__ = "uploaded_documents"
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255))
    file_type = db.Column(db.String(10))   # pdf, txt, csv
    file_size = db.Column(db.Integer)      # bytes
    file_path = db.Column(db.String(500))
    description = db.Column(db.Text)
    is_indexed = db.Column(db.Boolean, default=False)
    chunk_count = db.Column(db.Integer, default=0)
    uploaded_by = db.Column(db.String(100))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "original_filename": self.original_filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "description": self.description,
            "is_indexed": self.is_indexed,
            "chunk_count": self.chunk_count,
            "uploaded_by": self.uploaded_by,
            "uploaded_at": self.uploaded_at.isoformat(),
        }
