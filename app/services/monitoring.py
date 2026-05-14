from __future__ import annotations


def evaluate_monitoring(system, metric_name: str, observed_value: float) -> dict[str, object]:
    baseline = next(
        (item for item in system.baselines if item.metric_name.strip().lower() == metric_name.strip().lower()),
        system.active_baseline,
    )

    if baseline is None:
        return {
            "metric_name": metric_name,
            "observed_value": observed_value,
            "baseline_value": 0.0,
            "threshold_value": 0.0,
            "deviation_percent": 0.0,
            "conclusion": "needs_baseline",
            "alert_payload": None,
        }

    deviation_percent = 0.0
    if baseline.baseline_value:
        deviation_percent = ((observed_value - baseline.baseline_value) / baseline.baseline_value) * 100

    conclusion = "compliant"
    alert_payload = None
    if observed_value < baseline.threshold_value:
        conclusion = "alert"
        severity = "critical" if system.bpx_criticality == "high" else "warning"
        alert_payload = {
            "severity": severity,
            "title": f"Desvio em {metric_name} para {system.name}",
            "recommended_action": (
                "Abrir investigacao, revisar baseline e reavaliar FMEA imediatamente."
                if severity == "critical"
                else "Revisar tendencia da metrica e acompanhar proxima medicao."
            ),
        }

    return {
        "metric_name": metric_name,
        "observed_value": observed_value,
        "baseline_value": baseline.baseline_value,
        "threshold_value": baseline.threshold_value,
        "deviation_percent": deviation_percent,
        "conclusion": conclusion,
        "alert_payload": alert_payload,
    }