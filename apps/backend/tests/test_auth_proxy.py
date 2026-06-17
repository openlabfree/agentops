from __future__ import annotations

import pytest

from auth_proxy import AuthContext, AuthError, AuthErrorCode, has_permission, validate_bearer_token


def test_role_permission_matrix() -> None:
    assert has_permission(("viewer",), "catalog:read")
    assert not has_permission(("viewer",), "catalog:write")
    assert has_permission(("editor",), "catalog:write")
    assert not has_permission(("editor",), "catalog:delete")
    assert has_permission(("admin",), "catalog:delete")
    assert has_permission(("admin",), "audit:read")
    assert not has_permission(("editor",), "audit:read")


def test_validate_bearer_token_missing_header() -> None:
    with pytest.raises(AuthError) as exc:
        validate_bearer_token(
            None,
            issuer="issuer",
            audience="audience",
            dev_jwt_secret="secret",
        )
    assert exc.value.code == AuthErrorCode.UNAUTHORIZED


def test_validate_bearer_token_dev_hs256() -> None:
    import jwt
    from datetime import datetime, timedelta, timezone

    token = jwt.encode(
        {
            "sub": "user-1",
            "roles": ["admin"],
            "iss": "issuer",
            "aud": "audience",
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        },
        "secret",
        algorithm="HS256",
    )
    context = validate_bearer_token(
        f"Bearer {token}",
        issuer="issuer",
        audience="audience",
        dev_jwt_secret="secret",
    )
    assert isinstance(context, AuthContext)
    assert context.subject == "user-1"
    assert context.roles == ("admin",)
