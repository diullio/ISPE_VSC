from datetime import datetime

from .extensions import db


class SystemRecord(db.Model):
    __tablename__ = "systems"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    version = db.Column(db.String(40), nullable=False)
    owner = db.Column(db.String(120), nullable=False)
    algorithm_type = db.Column(db.String(40), nullable=False)
    output_nature = db.Column(db.String(40), nullable=False)
    bpx_criticality = db.Column(db.String(20), nullable=False)
    autonomy_level = db.Column(db.String(40), nullable=False)
    intended_use = db.Column(db.Text, nullable=False)
    limitations = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="draft")
    compliance_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
    baselines = db.relationship(
        "BaselineRecord",
        back_populates="system",
        cascade="all, delete-orphan",
        order_by="desc(BaselineRecord.approved_at)",
    )
    fmea_items = db.relationship(
        "FMEARecord",
        back_populates="system",
        cascade="all, delete-orphan",
        order_by="desc(FMEARecord.updated_at)",
    )
    monitoring_records = db.relationship(
        "MonitoringRecord",
        back_populates="system",
        cascade="all, delete-orphan",
        order_by="desc(MonitoringRecord.measured_at)",
    )
    alerts = db.relationship(
        "AlertRecord",
        back_populates="system",
        cascade="all, delete-orphan",
        order_by="desc(AlertRecord.created_at)",
    )
    audit_events = db.relationship(
        "AuditEvent",
        back_populates="system",
        cascade="all, delete-orphan",
        order_by="desc(AuditEvent.created_at)",
    )
    evidence_records = db.relationship(
        "EvidenceRecord",
        back_populates="system",
        cascade="all, delete-orphan",
        order_by="desc(EvidenceRecord.created_at)",
    )

    @property
    def requires_human_review(self) -> bool:
        return self.algorithm_type == "llm" or self.output_nature == "probabilistic"

    @property
    def status_label(self) -> str:
        labels = {
            "draft": "Rascunho",
            "in_review": "Em revisao",
            "blocked": "Bloqueado",
            "approved": "Aprovado",
        }
        return labels.get(self.status, self.status.title())

    @property
    def active_baseline(self):
        return self.baselines[0] if self.baselines else None

    @property
    def open_high_risks(self) -> int:
        return sum(
            1
            for item in self.fmea_items
            if item.risk_class == "high" and item.status in {"open", "mitigating"}
        )

    @property
    def active_alerts(self) -> int:
        return sum(1 for alert in self.alerts if alert.status == "open")

    @property
    def latest_monitoring(self):
        return self.monitoring_records[0] if self.monitoring_records else None


class BaselineRecord(db.Model):
    __tablename__ = "baselines"

    id = db.Column(db.Integer, primary_key=True)
    system_id = db.Column(db.Integer, db.ForeignKey("systems.id"), nullable=False)
    metric_name = db.Column(db.String(80), nullable=False)
    baseline_value = db.Column(db.Float, nullable=False)
    threshold_value = db.Column(db.Float, nullable=False)
    evidence_source = db.Column(db.String(160), nullable=False)
    approved_by = db.Column(db.String(120), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    approved_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    system = db.relationship("SystemRecord", back_populates="baselines")


class FMEARecord(db.Model):
    __tablename__ = "fmea_items"

    id = db.Column(db.Integer, primary_key=True)
    system_id = db.Column(db.Integer, db.ForeignKey("systems.id"), nullable=False)
    failure_mode = db.Column(db.String(120), nullable=False)
    effect_description = db.Column(db.Text, nullable=False)
    cause_description = db.Column(db.Text, nullable=False)
    current_controls = db.Column(db.Text, nullable=False)
    severity = db.Column(db.Integer, nullable=False)
    probability = db.Column(db.Integer, nullable=False)
    detectability = db.Column(db.Integer, nullable=False)
    rpn = db.Column(db.Integer, nullable=False)
    risk_class = db.Column(db.String(20), nullable=False)
    decision = db.Column(db.String(80), nullable=False)
    mitigation_actions = db.Column(db.Text, nullable=False)
    xai_evidence_summary = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="open")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    system = db.relationship("SystemRecord", back_populates="fmea_items")
    evidence_records = db.relationship(
        "EvidenceRecord",
        back_populates="fmea_item",
        cascade="all, delete-orphan",
        order_by="desc(EvidenceRecord.created_at)",
    )

    @property
    def risk_class_label(self) -> str:
        labels = {
            "low": "Baixo",
            "medium": "Medio",
            "high": "Alto",
        }
        return labels.get(self.risk_class, self.risk_class.title())

    @property
    def status_label(self) -> str:
        labels = {
            "open": "Aberto",
            "mitigating": "Mitigando",
            "accepted": "Aceito",
            "closed": "Fechado",
        }
        return labels.get(self.status, self.status.title())


class MonitoringRecord(db.Model):
    __tablename__ = "monitoring_records"

    id = db.Column(db.Integer, primary_key=True)
    system_id = db.Column(db.Integer, db.ForeignKey("systems.id"), nullable=False)
    metric_name = db.Column(db.String(80), nullable=False)
    observed_value = db.Column(db.Float, nullable=False)
    baseline_value = db.Column(db.Float, nullable=False)
    threshold_value = db.Column(db.Float, nullable=False)
    deviation_percent = db.Column(db.Float, nullable=False)
    conclusion = db.Column(db.String(30), nullable=False)
    reviewer_notes = db.Column(db.Text, nullable=True)
    measured_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    system = db.relationship("SystemRecord", back_populates="monitoring_records")
    alerts = db.relationship(
        "AlertRecord",
        back_populates="monitoring_record",
        cascade="all, delete-orphan",
    )

    @property
    def conclusion_label(self) -> str:
        labels = {
            "compliant": "Conforme",
            "alert": "Alerta de desvio",
            "needs_baseline": "Sem baseline",
        }
        return labels.get(self.conclusion, self.conclusion.title())


class AlertRecord(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    system_id = db.Column(db.Integer, db.ForeignKey("systems.id"), nullable=False)
    monitoring_record_id = db.Column(
        db.Integer,
        db.ForeignKey("monitoring_records.id"),
        nullable=True,
    )
    severity = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    recommended_action = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="open")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    system = db.relationship("SystemRecord", back_populates="alerts")
    monitoring_record = db.relationship("MonitoringRecord", back_populates="alerts")

    @property
    def severity_label(self) -> str:
        labels = {
            "critical": "Critico",
            "warning": "Atencao",
            "info": "Informativo",
        }
        return labels.get(self.severity, self.severity.title())

    @property
    def status_label(self) -> str:
        labels = {
            "open": "Aberto",
            "resolved": "Resolvido",
        }
        return labels.get(self.status, self.status.title())


class AuditEvent(db.Model):
    __tablename__ = "audit_events"

    id = db.Column(db.Integer, primary_key=True)
    system_id = db.Column(db.Integer, db.ForeignKey("systems.id"), nullable=True)
    entity_type = db.Column(db.String(60), nullable=False)
    entity_id = db.Column(db.Integer, nullable=True)
    action = db.Column(db.String(60), nullable=False)
    actor = db.Column(db.String(120), nullable=False, default="system")
    summary = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    system = db.relationship("SystemRecord", back_populates="audit_events")


class EvidenceRecord(db.Model):
    __tablename__ = "evidence_records"

    id = db.Column(db.Integer, primary_key=True)
    system_id = db.Column(db.Integer, db.ForeignKey("systems.id"), nullable=False)
    fmea_id = db.Column(db.Integer, db.ForeignKey("fmea_items.id"), nullable=True)
    title = db.Column(db.String(160), nullable=False)
    technique = db.Column(db.String(40), nullable=False)
    summary = db.Column(db.Text, nullable=True)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False, unique=True)
    content_type = db.Column(db.String(120), nullable=False)
    file_size = db.Column(db.Integer, nullable=False, default=0)
    uploaded_by = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    system = db.relationship("SystemRecord", back_populates="evidence_records")
    fmea_item = db.relationship("FMEARecord", back_populates="evidence_records")

    @property
    def technique_label(self) -> str:
        labels = {
            "shap": "SHAP",
            "lime": "LIME",
            "heatmap": "Heatmap",
            "technical_opinion": "Parecer tecnico",
            "other": "Outro",
        }
        return labels.get(self.technique, self.technique.title())
