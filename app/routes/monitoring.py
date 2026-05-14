from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import AlertRecord, MonitoringRecord, SystemRecord
from ..services.audit import log_event
from ..services.monitoring import evaluate_monitoring


bp = Blueprint("monitoring", __name__)


@bp.get("/monitoring")
def monitoring_dashboard():
    records = MonitoringRecord.query.order_by(MonitoringRecord.measured_at.desc()).limit(10).all()
    return render_template("monitoring/index.html", records=records)


@bp.route("/systems/<int:system_id>/monitoring", methods=["GET", "POST"])
def system_monitoring(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)

    if request.method == "POST":
        metric_name = request.form.get("metric_name", "").strip()
        observed_value = float(request.form.get("observed_value", 0) or 0)
        notes = request.form.get("reviewer_notes", "").strip() or None

        evaluation = evaluate_monitoring(system, metric_name, observed_value)
        record = MonitoringRecord(
            system=system,
            metric_name=evaluation["metric_name"],
            observed_value=evaluation["observed_value"],
            baseline_value=evaluation["baseline_value"],
            threshold_value=evaluation["threshold_value"],
            deviation_percent=evaluation["deviation_percent"],
            conclusion=evaluation["conclusion"],
            reviewer_notes=notes,
        )
        db.session.add(record)
        db.session.flush()
        log_event(
            session=db.session,
            action="create",
            entity_type="monitoring",
            entity_id=record.id,
            system=system,
            summary=(
                f"Medicao {record.metric_name} registrada com observado {record.observed_value:.2f} "
                f"e conclusao {record.conclusion}."
            ),
        )

        alert_payload = evaluation["alert_payload"]
        if alert_payload:
            alert = AlertRecord(
                system=system,
                monitoring_record=record,
                severity=alert_payload["severity"],
                title=alert_payload["title"],
                recommended_action=alert_payload["recommended_action"],
            )
            db.session.add(alert)
            db.session.flush()
            log_event(
                session=db.session,
                action="create",
                entity_type="alert",
                entity_id=alert.id,
                system=system,
                summary=f"Alerta {alert.severity} aberto: {alert.title}",
            )

        db.session.commit()

        if alert_payload:
            flash("Metrica registrada com alerta automatico de desvio.", "warning")
        elif evaluation["conclusion"] == "needs_baseline":
            flash("Metrica registrada, mas o sistema ainda nao possui baseline compatível.", "warning")
        else:
            flash("Metrica registrada como conforme com a baseline.", "success")

        return redirect(url_for("monitoring.system_monitoring", system_id=system.id))

    return render_template(
        "monitoring/system.html",
        system=system,
        records=system.monitoring_records,
    )


@bp.get("/alerts")
def alerts():
    items = AlertRecord.query.order_by(AlertRecord.created_at.desc()).all()
    return render_template("alerts/list.html", items=items)


@bp.get("/reviews")
def reviews():
    return render_template("reviews/index.html")
