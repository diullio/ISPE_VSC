from flask import Blueprint, render_template

from ..models import SystemRecord


bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    systems = SystemRecord.query.order_by(SystemRecord.created_at.desc()).all()
    recent_alerts = []
    for system in systems:
        recent_alerts.extend(system.alerts[:2])
    recent_alerts = sorted(recent_alerts, key=lambda item: item.created_at, reverse=True)[:5]
    metrics = {
        "systems_total": len(systems),
        "critical_total": sum(1 for system in systems if system.bpx_criticality == "high"),
        "blocked_total": sum(1 for system in systems if system.status == "blocked"),
        "baseline_total": sum(1 for system in systems if system.active_baseline),
        "high_risk_total": sum(system.open_high_risks for system in systems),
        "active_alert_total": sum(system.active_alerts for system in systems),
        "under_review_total": sum(
            1 for system in systems if system.status in {"draft", "in_review"}
        ),
    }
    recent_systems = systems[:5]
    return render_template(
        "dashboard/index.html",
        metrics=metrics,
        recent_systems=recent_systems,
        recent_alerts=recent_alerts,
    )
