from __future__ import annotations

from app import create_app
from app.extensions import db
from pathlib import Path

from app.config import UPLOAD_DIR
from app.models import AlertRecord, AuditEvent, BaselineRecord, EvidenceRecord, FMEARecord, MonitoringRecord, SystemRecord
from app.services.audit import log_event
from app.services.monitoring import evaluate_monitoring
from app.services.risk import calculate_rpn, classify_risk


SYSTEM_SEEDS = [
    {
        "name": "Vision Batch Review",
        "version": "2.3",
        "owner": "Ana Martins",
        "algorithm_type": "deep_learning",
        "output_nature": "probabilistic",
        "bpx_criticality": "high",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Inspecao visual de frascos e deteccao de particulados em linha piloto.",
        "limitations": "Sensivel a mudancas bruscas de iluminacao e setup de camera.",
        "status": "in_review",
    },
    {
        "name": "Deviation Triage Copilot",
        "version": "1.5",
        "owner": "Carlos Nogueira",
        "algorithm_type": "llm",
        "output_nature": "probabilistic",
        "bpx_criticality": "high",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Sugerir classificacao inicial de desvios de qualidade para revisao por QA.",
        "limitations": "Nao deve aprovar CAPA ou encerrar desvios automaticamente.",
        "status": "in_review",
    },
    {
        "name": "Yield Forecast Engine",
        "version": "4.1",
        "owner": "Marina Lopes",
        "algorithm_type": "supervised",
        "output_nature": "deterministic",
        "bpx_criticality": "medium",
        "autonomy_level": "autonomous",
        "intended_use": "Projetar rendimento de lote com base em historico de processo.",
        "limitations": "Nao cobre setups de campanha fora do historico validado.",
        "status": "approved",
    },
    {
        "name": "Stability Signal Miner",
        "version": "3.0",
        "owner": "Fabio Rezende",
        "algorithm_type": "unsupervised",
        "output_nature": "probabilistic",
        "bpx_criticality": "medium",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Identificar agrupamentos anormais em estudos de estabilidade.",
        "limitations": "Clusters precisam de interpretacao estatistica por especialista.",
        "status": "in_review",
    },
    {
        "name": "Lab OOS Classifier",
        "version": "2.0",
        "owner": "Luciana Prado",
        "algorithm_type": "supervised",
        "output_nature": "deterministic",
        "bpx_criticality": "high",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Priorizar investigacao laboratorial de resultados fora de especificacao.",
        "limitations": "Nao substitui aprovacao tecnica do laboratorio.",
        "status": "approved",
    },
    {
        "name": "Complaint Signal Radar",
        "version": "1.8",
        "owner": "Renata Teixeira",
        "algorithm_type": "llm",
        "output_nature": "probabilistic",
        "bpx_criticality": "medium",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Resumir reclamacoes e sugerir temas recorrentes para farmacovigilancia.",
        "limitations": "Nao classifica gravidade final nem gera submissao regulatoria.",
        "status": "in_review",
    },
    {
        "name": "Cleanroom Trend Watch",
        "version": "5.2",
        "owner": "Patricia Gomes",
        "algorithm_type": "supervised",
        "output_nature": "deterministic",
        "bpx_criticality": "medium",
        "autonomy_level": "autonomous",
        "intended_use": "Analisar tendencia de particulas e micro monitoramento ambiental.",
        "limitations": "Nao substitui investigacao microbiologica formal.",
        "status": "approved",
    },
    {
        "name": "Artwork Proof Reader",
        "version": "0.9",
        "owner": "Helena Costa",
        "algorithm_type": "deep_learning",
        "output_nature": "probabilistic",
        "bpx_criticality": "low",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Apoiar revisao de arte de rotulagem e cartucho.",
        "limitations": "Toda aprovacao final de artwork permanece humana.",
        "status": "in_review",
    },
    {
        "name": "Warehouse Excursion Predictor",
        "version": "2.7",
        "owner": "Eduardo Mello",
        "algorithm_type": "supervised",
        "output_nature": "deterministic",
        "bpx_criticality": "medium",
        "autonomy_level": "autonomous",
        "intended_use": "Prever excursao de temperatura em armazenagem e transporte.",
        "limitations": "Nao substitui tratativa de eventos confirmados.",
        "status": "approved",
    },
    {
        "name": "Pharma Doc Summarizer",
        "version": "1.2",
        "owner": "Julio Azevedo",
        "algorithm_type": "llm",
        "output_nature": "probabilistic",
        "bpx_criticality": "low",
        "autonomy_level": "human_in_the_loop",
        "intended_use": "Resumir SOPs e protocolos para apoio a treinamento interno.",
        "limitations": "Nao publica documentos e nao substitui leitura oficial.",
        "status": "in_review",
    },
]


def create_baseline(system: SystemRecord, metric_name: str, baseline_value: float, threshold_value: float, approved_by: str):
    baseline = BaselineRecord(
        system=system,
        metric_name=metric_name,
        baseline_value=baseline_value,
        threshold_value=threshold_value,
        evidence_source="Relatorio de qualificacao de performance",
        approved_by=approved_by,
        notes="Carga inicial do ambiente de demonstracao.",
    )
    db.session.add(baseline)
    db.session.flush()
    log_event(
        session=db.session,
        action="create",
        entity_type="baseline",
        entity_id=baseline.id,
        system=system,
        actor=approved_by,
        summary=f"Baseline de {metric_name} criada no seed com valor {baseline_value:.2f}.",
    )
    return baseline


def create_fmea(system: SystemRecord, failure_mode: str, severity: int, probability: int, detectability: int, mitigation: str, status: str = "open"):
    rpn = calculate_rpn(severity, probability, detectability)
    item = FMEARecord(
        system=system,
        failure_mode=failure_mode,
        effect_description="Impacto potencial na qualidade do produto ou integridade dos dados.",
        cause_description="Causa modelada para refletir condicao operacional realista.",
        current_controls="Revisao humana, monitoramento de tendencia e investigacao formal.",
        severity=severity,
        probability=probability,
        detectability=detectability,
        rpn=rpn,
        risk_class=classify_risk(rpn),
        decision="Executar mitigacao e reavaliar risco.",
        mitigation_actions=mitigation,
        xai_evidence_summary="Parecer tecnico e evidencias documentais anexadas ao dossie do modelo.",
        status=status,
    )
    db.session.add(item)
    db.session.flush()
    log_event(
        session=db.session,
        action="create",
        entity_type="fmea",
        entity_id=item.id,
        system=system,
        summary=f"FMEA seeded para {failure_mode} com RPN {rpn}.",
    )
    return item


def create_evidence(system: SystemRecord, fmea_item: FMEARecord | None, technique: str, title: str, uploaded_by: str):
    safe_title = title.lower().replace(" ", "_")
    stored_filename = f"seed_{system.id}_{safe_title}.txt"
    file_path = Path(UPLOAD_DIR) / stored_filename
    file_path.write_text(
        f"Evidencia simulada para {system.name}\nTecnica: {technique}\nTitulo: {title}\n",
        encoding="utf-8",
    )
    evidence = EvidenceRecord(
        system=system,
        fmea_item=fmea_item,
        title=title,
        technique=technique,
        summary="Arquivo documental simulado para o espelho de producao.",
        original_filename=f"{safe_title}.txt",
        stored_filename=stored_filename,
        content_type="text/plain",
        file_size=file_path.stat().st_size,
        uploaded_by=uploaded_by,
    )
    db.session.add(evidence)
    db.session.flush()
    log_event(
        session=db.session,
        action="create",
        entity_type="evidence",
        entity_id=evidence.id,
        system=system,
        actor=uploaded_by,
        summary=f"Evidencia seeded: {evidence.title}.",
    )
    return evidence


def create_monitoring(system: SystemRecord, metric_name: str, observed_value: float, reviewer_notes: str):
    evaluation = evaluate_monitoring(system, metric_name, observed_value)
    record = MonitoringRecord(
        system=system,
        metric_name=evaluation["metric_name"],
        observed_value=evaluation["observed_value"],
        baseline_value=evaluation["baseline_value"],
        threshold_value=evaluation["threshold_value"],
        deviation_percent=evaluation["deviation_percent"],
        conclusion=evaluation["conclusion"],
        reviewer_notes=reviewer_notes,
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
            f"Seed de monitoramento para {metric_name} com valor {observed_value:.2f} "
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
            summary=f"Seed gerou alerta {alert.severity}: {alert.title}",
        )


def reset_database():
    db.session.query(AlertRecord).delete()
    db.session.query(MonitoringRecord).delete()
    db.session.query(FMEARecord).delete()
    db.session.query(BaselineRecord).delete()
    db.session.query(EvidenceRecord).delete()
    db.session.query(AuditEvent).delete()
    db.session.query(SystemRecord).delete()
    db.session.commit()
    for file_path in Path(UPLOAD_DIR).glob("seed_*.txt"):
        file_path.unlink()


def seed():
    approved_by = "QA Seed Bot"
    for index, payload in enumerate(SYSTEM_SEEDS, start=1):
        system = SystemRecord(**payload, compliance_notes="Carga inicial de demonstracao.")
        db.session.add(system)
        db.session.flush()
        log_event(
            session=db.session,
            action="create",
            entity_type="system",
            entity_id=system.id,
            system=system,
            actor=system.owner,
            summary=f"Sistema seeded: {system.name} v{system.version}.",
        )

        baseline_value = round(0.95 - (index * 0.015), 2)
        threshold_value = round(baseline_value - 0.05, 2)
        metric_name = "F1-score" if index % 2 else "Sensibilidade"
        create_baseline(system, metric_name, baseline_value, threshold_value, approved_by)

        first_fmea = create_fmea(
            system,
            "data_drift" if index % 2 else "bias",
            severity=7 + (index % 3),
            probability=3 + (index % 4),
            detectability=3 + (index % 5),
            mitigation="Reforcar revisao humana, recalibrar dados e revisar split de validacao.",
            status="mitigating" if index % 3 == 0 else "open",
        )
        create_fmea(
            system,
            "hallucination" if system.algorithm_type == "llm" else "overfitting",
            severity=5 + (index % 4),
            probability=2 + (index % 3),
            detectability=4 + (index % 4),
            mitigation="Atualizar checklist de aprovacao e revisar evidencias XAI.",
            status="accepted" if index % 4 == 0 else "open",
        )
        create_evidence(
            system,
            first_fmea,
            "technical_opinion" if index % 2 else "shap",
            f"Evidencia regulatoria {index}",
            approved_by,
        )

        create_monitoring(
            system,
            metric_name,
            round(baseline_value - (0.02 if index % 3 else 0.08), 2),
            "Carga operacional simulada para espelho de producao.",
        )
        create_monitoring(
            system,
            metric_name,
            round(baseline_value - 0.01, 2),
            "Nova leitura simulada apos ajuste operacional.",
        )

    db.session.commit()


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
        reset_database()
        seed()
        print(f"Seed concluido com {SystemRecord.query.count()} sistemas.")