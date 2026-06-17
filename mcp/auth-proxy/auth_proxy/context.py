from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AuthContext:
    subject: str
    roles: tuple[str, ...]
    email: str | None = None
    token_id: str | None = None

    @property
    def role_list(self) -> list[str]:
        return list(self.roles)
