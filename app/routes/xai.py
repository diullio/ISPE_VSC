from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for

from ..extensions import db
from ..models import EvidenceRecord, FMEARecord, SystemRecord
from ..services.audit import log_event
from ..services.evidence import allowed_evidence_file, evidence_path, store_evidence_file


bp = Blueprint("xai", __name__)

TECHNIQUE_OPTIONS = [
    ("shap", "SHAP"),
    ("lime", "LIME"),
    ("heatmap", "Heatmap"),
    ("technical_opinion", "Parecer tecnico"),
    ("other", "Outro"),
]


@bp.route("/systems/<int:system_id>/evidences", methods=["GET", "POST"])
def manage_evidences(system_id: int):
    system = SystemRecord.query.get_or_404(system_id)

    if request.method == "POST":
        uploaded_file = request.files.get("evidence_file")
        if uploaded_file is None or not uploaded_file.filename:
            flash("Selecione um arquivo de evidencia para upload.", "warning")
            return redirect(url_for("xai.manage_evidences", system_id=system.id))

        if not allowed_evidence_file(uploaded_file.filename):
            flash("Formato de arquivo nao permitido para evidencia.", "danger")
            return redirect(url_for("xai.manage_evidences", system_id=system.id))

        stored_filename, file_size = store_evidence_file(uploaded_file)
        fmea_id = request.form.get("fmea_id", type=int)
        fmea_item = FMEARecord.query.get(fmea_id) if fmea_id else None
        if fmea_item and fmea_item.system_id != system.id:
            flash("A evidencia precisa apontar para um item FMEA do mesmo sistema.", "danger")
            return redirect(url_for("xai.manage_evidences", system_id=system.id))

        evidence = EvidenceRecord(
            system=system,
            fmea_item=fmea_item,
            title=request.form.get("title", "").strip() or uploaded_file.filename,
            technique=request.form.get("technique", "technical_opinion"),
            summary=request.form.get("summary", "").strip() or None,
            original_filename=uploaded_file.filename,
            stored_filename=stored_filename,
            content_type=uploaded_file.mimetype or "application/octet-stream",
            file_size=file_size,
            uploaded_by=request.form.get("uploaded_by", "").strip() or "Operador",
        )
        db.session.add(evidence)
        db.session.flush()
        log_event(
            session=db.session,
            action="create",
            entity_type="evidence",
            entity_id=evidence.id,
            system=system,
            actor=evidence.uploaded_by,
            summary=f"Evidencia {evidence.original_filename} anexada como {evidence.technique_label}.",
        )
        db.session.commit()
        flash("Evidencia anexada com sucesso.", "success")
        return redirect(url_for("xai.manage_evidences", system_id=system.id))

    return render_template(
        "xai/index.html",
        system=system,
        evidences=system.evidence_records,
        fmea_items=system.fmea_items,
        technique_options=TECHNIQUE_OPTIONS,
    )


@bp.get("/evidences/<int:evidence_id>/download")
def download_evidence(evidence_id: int):
    evidence = EvidenceRecord.query.get_or_404(evidence_id)
    file_path = evidence_path(evidence.stored_filename)
    return send_file(file_path, as_attachment=True, download_name=evidence.original_filename, mimetype=evidence.content_type)