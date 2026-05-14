from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import FMEARecord, SystemRecord
from ..services.audit import log_event
from ..services.risk import FAILURE_MODE_OPTIONS, calculate_rpn, classify_risk


bp = Blueprint("fmea", __name__, url_prefix="/fmea")


@bp.get("")
def list_fmea():
    items = FMEARecord.query.order_by(FMEARecord.updated_at.desc()).all()
    return render_template("fmea/list.html", items=items, system=None)


@bp.get("/systems/<int:system_id>")
def list_system_fmea(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)
    return render_template("fmea/list.html", items=system.fmea_items, system=system)


@bp.route("/systems/<int:system_id>/new", methods=["GET", "POST"])
def create_fmea(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)
    form_data = _extract_form_data(request.form)

    if request.method == "POST":
        rpn = calculate_rpn(
            form_data["severity"],
            form_data["probability"],
            form_data["detectability"],
        )
        item = FMEARecord(
            system=system,
            failure_mode=form_data["failure_mode"],
            effect_description=form_data["effect_description"],
            cause_description=form_data["cause_description"],
            current_controls=form_data["current_controls"],
            severity=form_data["severity"],
            probability=form_data["probability"],
            detectability=form_data["detectability"],
            rpn=rpn,
            risk_class=classify_risk(rpn),
            decision=form_data["decision"],
            mitigation_actions=form_data["mitigation_actions"],
            xai_evidence_summary=form_data["xai_evidence_summary"],
            status=form_data["status"],
        )
        db.session.add(item)
        db.session.flush()
        log_event(
            session=db.session,
            action="create",
            entity_type="fmea",
            entity_id=item.id,
            system=system,
            summary=(
                f"Analise FMEA criada para {item.failure_mode} com RPN {item.rpn} "
                f"e classe {item.risk_class}."
            ),
        )
        db.session.commit()
        flash("Analise FMEA registrada com sucesso.", "success")
        return redirect(url_for("fmea.detail_fmea", fmea_id=item.id))

    preview_rpn = calculate_rpn(
        form_data["severity"], form_data["probability"], form_data["detectability"]
    )
    return render_template(
        "fmea/form.html",
        system=system,
        form_data=form_data,
        failure_mode_options=FAILURE_MODE_OPTIONS,
        preview_rpn=preview_rpn,
        preview_risk_class=classify_risk(preview_rpn),
    )


@bp.get("/<int:fmea_id>")
def detail_fmea(fmea_id: int):
    item = FMEARecord.query.get_or_404(fmea_id)
    return render_template("fmea/detail.html", item=item)


def _extract_form_data(form) -> dict[str, int | str | None]:
    return {
        "failure_mode": form.get("failure_mode", FAILURE_MODE_OPTIONS[0][0]),
        "effect_description": form.get("effect_description", "").strip(),
        "cause_description": form.get("cause_description", "").strip(),
        "current_controls": form.get("current_controls", "").strip(),
        "severity": int(form.get("severity", 1) or 1),
        "probability": int(form.get("probability", 1) or 1),
        "detectability": int(form.get("detectability", 1) or 1),
        "decision": form.get("decision", "Avaliar mitigacao imediata").strip(),
        "mitigation_actions": form.get("mitigation_actions", "").strip(),
        "xai_evidence_summary": form.get("xai_evidence_summary", "").strip() or None,
        "status": form.get("status", "open"),
    }
