from datetime import datetime

from flask import Blueprint, Response, current_app, render_template, request

from ..models import AuditEvent, SystemRecord
from ..services.reporting import build_system_report_pdf


bp = Blueprint("audit", __name__)


@bp.get("/audit")
def audit_log():
    system_id = request.args.get("system_id", type=int)
    action = request.args.get("action", "").strip()

    query = AuditEvent.query.order_by(AuditEvent.created_at.desc())
    if system_id:
        query = query.filter(AuditEvent.system_id == system_id)
    if action:
        query = query.filter(AuditEvent.action == action)

    items = query.limit(200).all()
    systems = SystemRecord.query.order_by(SystemRecord.name.asc()).all()
    return render_template(
        "audit/index.html",
        items=items,
        systems=systems,
        selected_system_id=system_id,
        selected_action=action,
    )


@bp.get("/reports/systems/<int:system_id>")
def system_report(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)
    return render_template(
        "reports/system_report.html",
        system=system,
        baseline=system.active_baseline,
        fmea_items=system.fmea_items,
        monitoring_records=system.monitoring_records[:10],
        alerts=system.alerts[:10],
        audit_events=system.audit_events[:25],
        evidences=system.evidence_records,
    )


@bp.get("/reports/systems/<int:system_id>/document")
def system_report_document(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)
    generated_at = datetime.now().strftime("%d/%m/%Y %H:%M")
    return render_template(
        "reports/system_report_document.html",
        system=system,
        baseline=system.active_baseline,
        fmea_items=system.fmea_items,
        monitoring_records=system.monitoring_records[:20],
        alerts=system.alerts[:20],
        audit_events=system.audit_events[:40],
        evidences=system.evidence_records,
        generated_at=generated_at,
    )


@bp.get("/reports/systems/<int:system_id>/pdf")
def system_report_pdf(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)
    generated_at = datetime.now().strftime("%d/%m/%Y %H:%M")
    html_content = render_template(
        "reports/system_report_document.html",
        system=system,
        baseline=system.active_baseline,
        fmea_items=system.fmea_items,
        monitoring_records=system.monitoring_records[:20],
        alerts=system.alerts[:20],
        audit_events=system.audit_events[:40],
        evidences=system.evidence_records,
        generated_at=generated_at,
    )
    payload = build_system_report_pdf(html_content, base_url=current_app.config.get("UPLOAD_DIR"))
    headers = {
        "Content-Disposition": f'attachment; filename="relatorio_{system.id}_{system.name.replace(" ", "_").lower()}.pdf"'
    }
    return Response(payload, mimetype="application/pdf", headers=headers)
