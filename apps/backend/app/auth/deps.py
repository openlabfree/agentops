from __future__ import annotations

from uuid import UUID, uuid4

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from auth_proxy import AuthContext, AuthError, AuthErrorCode, has_permission, validate_bearer_token

from app.config import settings
from app.db.session import get_db
from app.services.audit import AuditService

_bearer = HTTPBearer(auto_error=False)


def _auth_error_status(code: AuthErrorCode) -> int:
    if code == AuthErrorCode.FORBIDDEN:
        return 403
    if code == AuthErrorCode.AUTH_SERVICE_UNAVAILABLE:
        return 503
    return 401


def get_auth_context(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> AuthContext:
    header = None
    if credentials is not None:
        header = f"Bearer {credentials.credentials}"

    try:
        return validate_bearer_token(
            header,
            issuer=settings.auth_mcp_issuer,
            audience=settings.auth_mcp_audience,
            dev_jwt_secret=settings.auth_dev_jwt_secret,
            jwks_url=settings.auth_mcp_jwks_url,
        )
    except AuthError as exc:
        AuditService(db).log_auth_failed(
            request=request,
            message=exc.message,
            subject="anonymous",
        )
        raise HTTPException(
            status_code=_auth_error_status(exc.code),
            detail={"code": exc.code.value, "message": exc.message},
        ) from exc


def require_permission(permission: str):
    def dependency(
        request: Request,
        auth: AuthContext = Depends(get_auth_context),
        db: Session = Depends(get_db),
    ) -> AuthContext:
        if not has_permission(auth.roles, permission):
            AuditService(db).log_auth_denied(request=request, auth=auth, permission=permission)
            raise HTTPException(
                status_code=403,
                detail={"code": "FORBIDDEN", "message": "Forbidden"},
            )
        return auth

    return dependency


def get_request_id(request: Request) -> UUID:
    raw = request.headers.get("X-Request-Id")
    if raw:
        try:
            return UUID(raw)
        except ValueError:
            pass
    return uuid4()
