from __future__ import annotations

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "viewer": frozenset({"catalog:read", "audit:read"}),
    "editor": frozenset(
        {
            "catalog:read",
            "catalog:write",
            "content:write",
            "services:write",
            "promotions:write",
            "media:write",
        }
    ),
    "admin": frozenset(
        {
            "catalog:read",
            "catalog:write",
            "catalog:delete",
            "content:write",
            "services:write",
            "promotions:write",
            "promotions:delete",
            "media:write",
            "audit:read",
        }
    ),
}


def permissions_for_roles(roles: tuple[str, ...]) -> frozenset[str]:
    granted: set[str] = set()
    for role in roles:
        granted.update(ROLE_PERMISSIONS.get(role, frozenset()))
    return frozenset(granted)


def has_permission(roles: tuple[str, ...], permission: str) -> bool:
    return permission in permissions_for_roles(roles)
