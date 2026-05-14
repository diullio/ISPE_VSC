from __future__ import annotations


def validate_system_submission(payload: dict[str, str]) -> list[str]:
    errors: list[str] = []

    algorithm_type = payload.get("algorithm_type", "")
    output_nature = payload.get("output_nature", "")
    bpx_criticality = payload.get("bpx_criticality", "")
    autonomy_level = payload.get("autonomy_level", "")

    if algorithm_type == "llm" and autonomy_level != "human_in_the_loop":
        errors.append(
            "LLMs exigem human-in-the-loop antes de seguir para revisao regulatoria."
        )

    if (
        bpx_criticality == "high"
        and output_nature == "probabilistic"
        and autonomy_level != "human_in_the_loop"
    ):
        errors.append(
            "Aplicacoes BPx criticas com saida probabilistica exigem revisao humana obrigatoria."
        )

    if (
        bpx_criticality == "high"
        and algorithm_type == "llm"
        and autonomy_level != "human_in_the_loop"
    ):
        errors.append(
            "LLM em contexto BPx critico nao pode ser liberado sem revisao humana."
        )

    return errors


def derive_system_status(errors: list[str]) -> str:
    return "blocked" if errors else "in_review"
