from __future__ import annotations

from ipaddress import ip_address
from urllib.parse import urlparse
from uuid import UUID

from fastapi import Request
from sqlalchemy.orm import Session

from auth_proxy import AuthContext

from app.repositories.audit import AuditRepository

_FIGMA_MCP_HOST_FRAGMENT = "figma.com/api/mcp/asset"
_PRIVATE_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}


class AuditService:
    def __init__(self, db: Session) -> None:
        self.repo = AuditRepository(db)

    def _client_ip(self, request: Request) -> str | None:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        if request.client:
            return request.client.host
        return None

    def _user_agent(self, request: Request) -> str | None:
        agent = request.headers.get("User-Agent")
        if agent:
            return agent[:500]
        return None

    def log_auth_failed(self, *, request: Request, message: str, subject: str) -> None:
        self.repo.create(
            event_type="auth.failed",
            actor_subject=subject,
            actor_roles=[],
            action="authenticate",
            outcome="failure",
            http_method=request.method,
            http_path=request.url.path,
            client_ip=self._client_ip(request),
            user_agent=self._user_agent(request),
            metadata={"reason": message},
        )

    def log_auth_denied(self, *, request: Request, auth: AuthContext, permission: str) -> None:
        self.repo.create(
            event_type="auth.denied",
            actor_subject=auth.subject,
            actor_email=auth.email,
            actor_roles=auth.role_list,
            action="authorize",
            outcome="failure",
            http_method=request.method,
            http_path=request.url.path,
            client_ip=self._client_ip(request),
            user_agent=self._user_agent(request),
            metadata={"requiredPermission": permission},
        )

    def log_success(
        self,
        *,
        request: Request,
        auth: AuthContext,
        event_type: str,
        action: str,
        resource_type: str,
        resource_id: UUID,
        metadata: dict | None = None,
        request_id: UUID | None = None,
    ) -> None:
        self.repo.create(
            event_type=event_type,
            actor_subject=auth.subject,
            actor_email=auth.email,
            actor_roles=auth.role_list,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            outcome="success",
            http_method=request.method,
            http_path=request.url.path,
            client_ip=self._client_ip(request),
            user_agent=self._user_agent(request),
            request_id=request_id,
            metadata=metadata or {},
        )

    def log_failure(
        self,
        *,
        request: Request,
        auth: AuthContext,
        event_type: str,
        action: str,
        resource_type: str | None = None,
        resource_id: UUID | None = None,
        metadata: dict | None = None,
    ) -> None:
        self.repo.create(
            event_type=event_type,
            actor_subject=auth.subject,
            actor_email=auth.email,
            actor_roles=auth.role_list,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            outcome="failure",
            http_method=request.method,
            http_path=request.url.path,
            client_ip=self._client_ip(request),
            user_agent=self._user_agent(request),
            metadata=metadata or {},
        )


def validate_media_url(url: str, *, environment: str) -> None:
    if _FIGMA_MCP_HOST_FRAGMENT in url:
        raise ValueError("Figma MCP asset URLs are not allowed")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL must use http or https")

    host = (parsed.hostname or "").lower()
    if not host:
        raise ValueError("URL must include a host")

    if environment == "production":
        if host in _PRIVATE_HOSTS:
            raise ValueError("Private hosts are not allowed")
        try:
            addr = ip_address(host)
            if addr.is_private or addr.is_loopback or addr.is_link_local:
                raise ValueError("Private IP addresses are not allowed")
        except ValueError:
            pass
