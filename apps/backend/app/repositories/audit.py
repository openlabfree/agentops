from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.models.entities import AuditLog


class AuditRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        event_type: str,
        actor_subject: str,
        actor_roles: list[str],
        action: str,
        outcome: str,
        actor_email: str | None = None,
        resource_type: str | None = None,
        resource_id: UUID | None = None,
        http_method: str | None = None,
        http_path: str | None = None,
        client_ip: str | None = None,
        user_agent: str | None = None,
        request_id: UUID | None = None,
        metadata: dict | None = None,
    ) -> AuditLog:
        entry = AuditLog(
            id=uuid4(),
            event_type=event_type,
            actor_subject=actor_subject,
            actor_email=actor_email,
            actor_roles=actor_roles,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            outcome=outcome,
            http_method=http_method,
            http_path=http_path,
            client_ip=client_ip,
            user_agent=user_agent,
            request_id=request_id,
            metadata_json=metadata or {},
        )
        self.db.add(entry)
        self.db.commit()
        return entry
