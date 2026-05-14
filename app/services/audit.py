from __future__ import annotations

from ..models import AuditEvent


def log_event(
    *,
    session,
    action: str,
    entity_type: str,
    summary: str,
    system=None,
    entity_id: int | None = None,
    actor: str = "system",
) -> AuditEvent:
    event = AuditEvent(
        system=system,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        actor=actor,
        summary=summary,
    )
    session.add(event)
    return event