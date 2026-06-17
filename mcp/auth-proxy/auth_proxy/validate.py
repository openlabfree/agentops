from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import jwt

from auth_proxy.context import AuthContext
from auth_proxy.errors import AuthError, AuthErrorCode

_CLOCK_SKEW_SECONDS = 60
_ROLES_CLAIM = "roles"


def _extract_roles(payload: dict[str, Any]) -> tuple[str, ...]:
    raw_roles = payload.get(_ROLES_CLAIM, [])
    if isinstance(raw_roles, str):
        raw_roles = [raw_roles]
    if not isinstance(raw_roles, list):
        raise AuthError(AuthErrorCode.INVALID_TOKEN, "Invalid token")
    roles = tuple(str(role).strip() for role in raw_roles if str(role).strip())
    if not roles:
        raise AuthError(AuthErrorCode.INVALID_TOKEN, "Invalid token")
    return roles


def _decode_hs256(
    token: str,
    *,
    secret: str,
    issuer: str,
    audience: str,
) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            issuer=issuer,
            audience=audience,
            leeway=_CLOCK_SKEW_SECONDS,
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthError(AuthErrorCode.TOKEN_EXPIRED, "Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthError(AuthErrorCode.INVALID_TOKEN, "Invalid token") from exc


def _decode_jwks(
    token: str,
    *,
    jwks_url: str,
    issuer: str,
    audience: str,
) -> dict[str, Any]:
    try:
        from jwt import PyJWKClient
    except ImportError as exc:
        raise AuthError(
            AuthErrorCode.AUTH_SERVICE_UNAVAILABLE,
            "Authentication service unavailable",
        ) from exc

    try:
        signing_key = PyJWKClient(jwks_url).get_signing_key_from_jwt(token)
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=issuer,
            audience=audience,
            leeway=_CLOCK_SKEW_SECONDS,
            options={"require": ["exp", "sub"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthError(AuthErrorCode.TOKEN_EXPIRED, "Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthError(AuthErrorCode.INVALID_TOKEN, "Invalid token") from exc
    except Exception as exc:
        raise AuthError(AuthErrorCode.AUTH_SERVICE_UNAVAILABLE, "Authentication service unavailable") from exc


def validate_bearer_token(
    authorization_header: str | None,
    *,
    issuer: str,
    audience: str,
    dev_jwt_secret: str | None = None,
    jwks_url: str | None = None,
) -> AuthContext:
    if not authorization_header:
        raise AuthError(AuthErrorCode.UNAUTHORIZED, "Unauthorized")

    parts = authorization_header.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise AuthError(AuthErrorCode.INVALID_TOKEN, "Invalid token")

    token = parts[1].strip()
    if not issuer or not audience:
        raise AuthError(AuthErrorCode.AUTH_SERVICE_UNAVAILABLE, "Authentication service unavailable")

    if jwks_url:
        payload = _decode_jwks(token, jwks_url=jwks_url, issuer=issuer, audience=audience)
    elif dev_jwt_secret:
        payload = _decode_hs256(token, secret=dev_jwt_secret, issuer=issuer, audience=audience)
    else:
        raise AuthError(AuthErrorCode.AUTH_SERVICE_UNAVAILABLE, "Authentication service unavailable")

    subject = str(payload.get("sub", "")).strip()
    if not subject:
        raise AuthError(AuthErrorCode.INVALID_TOKEN, "Invalid token")

    exp = payload.get("exp")
    if isinstance(exp, (int, float)):
        expires_at = datetime.fromtimestamp(exp, tz=timezone.utc)
        now = datetime.now(timezone.utc)
        if expires_at < now and (now - expires_at).total_seconds() > _CLOCK_SKEW_SECONDS:
            raise AuthError(AuthErrorCode.TOKEN_EXPIRED, "Token expired")

    roles = _extract_roles(payload)
    email = payload.get("email")
    token_id = payload.get("jti")

    return AuthContext(
        subject=subject,
        roles=roles,
        email=str(email) if email else None,
        token_id=str(token_id) if token_id else None,
    )
