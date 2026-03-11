"""Repositorio de configuracoes do sistema."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.models import AppSettingModel


class SettingsRepository:
    """Persistencia de configuracoes (chave/valor)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, key: str) -> str | None:
        row = self.session.get(AppSettingModel, key)
        return row.value if row else None

    def set(self, key: str, value: str) -> None:
        row = self.session.get(AppSettingModel, key)
        if row:
            row.value = value
        else:
            self.session.add(AppSettingModel(key=key, value=value))
        self.session.commit()

    def list_all(self) -> dict[str, str]:
        rows = self.session.execute(select(AppSettingModel)).scalars().all()
        return {row.key: row.value for row in rows}
