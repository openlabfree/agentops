from __future__ import annotations

from enum import Enum


class AuthErrorCode(str, Enum):
    UNAUTHORIZED = "UNAUTHORIZED"
    INVALID_TOKEN = "INVALID_TOKEN"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    FORBIDDEN = "FORBIDDEN"
    AUTH_SERVICE_UNAVAILABLE = "AUTH_SERVICE_UNAVAILABLE"


class AuthError(Exception):
    def __init__(self, code: AuthErrorCode, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)
