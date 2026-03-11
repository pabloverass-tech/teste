"""Repositorio de auditoria."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.models import AuditLogModel


class AuditRepository:
    """Persistencia de logs de auditoria."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def log(
        self,
        *,
        actor: str,
        action: str,
        resource: str,
        resource_id: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.session.add(
            AuditLogModel(
                actor=actor,
                action=action,
                resource=resource,
                resource_id=resource_id,
                details=details,
            )
        )
        self.session.commit()

    def list_recent(self, limit: int = 50) -> list[AuditLogModel]:
        rows = self.session.execute(
            select(AuditLogModel).order_by(AuditLogModel.created_at.desc()).limit(limit)
        ).scalars().all()
        return list(rows)
