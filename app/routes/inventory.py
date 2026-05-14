from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import BaselineRecord, SystemRecord
from ..services.audit import log_event
from ..services.compliance import derive_system_status, validate_system_submission


bp = Blueprint("inventory", __name__, url_prefix="/systems")

ALGORITHM_OPTIONS = [
    ("supervised", "Supervisionado"),
    ("unsupervised", "Nao Supervisionado"),
    ("deep_learning", "Deep Learning"),
    ("llm", "LLM / IA Generativa"),
]

OUTPUT_OPTIONS = [
    ("deterministic", "Deterministica"),
    ("probabilistic", "Probabilistica / Dinamica"),
]

CRITICALITY_OPTIONS = [
    ("low", "Baixo"),
    ("medium", "Medio"),
    ("high", "Alto"),
]

AUTONOMY_OPTIONS = [
    ("autonomous", "Operacao autonoma"),
    ("human_in_the_loop", "Human-in-the-loop"),
]


@bp.get("")
def list_systems():
    systems = SystemRecord.query.order_by(SystemRecord.updated_at.desc()).all()
    return render_template("systems/list.html", systems=systems)


@bp.route("/new", methods=["GET", "POST"])
def create_system():
    form_data = _extract_form_data(request.form)

    if request.method == "POST":
        errors = validate_system_submission(form_data)
        system = SystemRecord(
            **form_data,
            status=derive_system_status(errors),
            compliance_notes="\n".join(errors) if errors else "Pronto para revisao inicial.",
        )
        db.session.add(system)
        db.session.flush()
        log_event(
            session=db.session,
            action="create",
            entity_type="system",
            entity_id=system.id,
            system=system,
            actor=system.owner or "system",
            summary=f"Sistema {system.name} v{system.version} cadastrado com status {system.status}.",
        )
        db.session.commit()

        if errors:
            flash("Sistema salvo com bloqueios regulatorios. Revise os pontos destacados.", "warning")
        else:
            flash("Sistema cadastrado e enviado para revisao inicial.", "success")

        return redirect(url_for("inventory.detail_system", system_id=system.id))

    return render_template(
        "systems/form.html",
        form_data=form_data,
        form_mode="create",
        algorithm_options=ALGORITHM_OPTIONS,
        output_options=OUTPUT_OPTIONS,
        criticality_options=CRITICALITY_OPTIONS,
        autonomy_options=AUTONOMY_OPTIONS,
    )


@bp.get("/<int:system_id>")
def detail_system(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)
    return render_template("systems/detail.html", system=system)


@bp.route("/<int:system_id>/baseline", methods=["GET", "POST"])
def manage_baseline(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)

    if request.method == "POST":
        baseline = BaselineRecord(
            system=system,
            metric_name=request.form.get("metric_name", "").strip(),
            baseline_value=float(request.form.get("baseline_value", 0) or 0),
            threshold_value=float(request.form.get("threshold_value", 0) or 0),
            evidence_source=request.form.get("evidence_source", "").strip(),
            approved_by=request.form.get("approved_by", "").strip(),
            notes=request.form.get("notes", "").strip() or None,
        )
        db.session.add(baseline)
        db.session.flush()
        log_event(
            session=db.session,
            action="create",
            entity_type="baseline",
            entity_id=baseline.id,
            system=system,
            actor=baseline.approved_by or "system",
            summary=(
                f"Baseline {baseline.metric_name} registrada com valor {baseline.baseline_value:.2f} "
                f"e limiar {baseline.threshold_value:.2f}."
            ),
        )
        db.session.commit()
        flash("Baseline registrada com sucesso.", "success")
        return redirect(url_for("inventory.manage_baseline", system_id=system.id))

    baselines = system.baselines
    return render_template("systems/baseline.html", system=system, baselines=baselines)


def _extract_form_data(form) -> dict[str, str]:
    return {
        "name": form.get("name", "").strip(),
        "version": form.get("version", "").strip(),
        "owner": form.get("owner", "").strip(),
        "algorithm_type": form.get("algorithm_type", "supervised"),
        "output_nature": form.get("output_nature", "deterministic"),
        "bpx_criticality": form.get("bpx_criticality", "low"),
        "autonomy_level": form.get("autonomy_level", "autonomous"),
        "intended_use": form.get("intended_use", "").strip(),
        "limitations": form.get("limitations", "").strip(),
    }
