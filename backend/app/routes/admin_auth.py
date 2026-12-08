"""Admin authentication API routes for login, token revocation (logout), and profile checking."""

from __future__ import annotations

import time

# Simple in‑memory store for login attempts per IP
_login_attempts: dict[str, list[float]] = {}
from fastapi import Request, HTTPException, Response, Depends, APIRouter
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
import os
import secrets

from backend.app.utils.admin_auth import (
    AdminAuthError,
    AdminConfigurationError,
    authenticate_admin,
    create_access_token,
    get_current_admin,
    revoke_token,
    validate_jwt_secret,
)
from backend.app.utils.config import Settings, get_settings
from backend.app.utils.schemas import (
    AdminLoginRequest,
    AdminLogoutResponse,
    AdminLoginResponse,
    AdminUserResponse,
    ErrorResponse,
)

router = APIRouter(prefix="/api/admin/auth", tags=["Admin Authentication"])
_bearer = HTTPBearer(auto_error=False)


def _cookie_security_flags() -> tuple[bool, str]:
    """Return (secure, samesite) cookie flags compatible with cross-origin HTTPS production."""
    is_production = os.getenv("PRODUCTION", "").strip().lower() == "true"
    return is_production, ("none" if is_production else "lax")


@router.post(
    "/login",
    response_model=AdminLoginResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid username or password."},
        503: {"model": ErrorResponse, "description": "Admin authentication not configured or weak secret."},
    },
    summary="Admin Login",
    description="Authenticates admin credentials using secure password comparison and issues a signed, expiring JWT access token.",
)
def admin_login(
    payload: AdminLoginRequest,
    request: Request,
    response: Response,
    settings: Settings = Depends(get_settings),
) -> AdminLoginResponse:
    # Rate limiting ... (same as before up to token creation)
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    attempts = _login_attempts.get(ip, [])
    attempts = [t for t in attempts if now - t < 60]
    _login_attempts[ip] = attempts
    if len(attempts) >= 5:
        raise HTTPException(status_code=429, detail="Too many login attempts. Try again later.")

    if not settings.admin_username or (not settings.admin_password and not settings.admin_password_hash):
        raise AdminConfigurationError("Admin credentials are not configured on this server.")

    valid_secret = validate_jwt_secret(settings.admin_jwt_secret)

    if not authenticate_admin(payload.username, payload.password, settings):
        attempts.append(now)
        _login_attempts[ip] = attempts
        raise AdminAuthError("Invalid username or password.")

    token, expires_in = create_access_token(
        subject=payload.username.strip(),
        secret_key=valid_secret,
        algorithm=settings.admin_jwt_algorithm,
        expires_delta_minutes=settings.admin_token_expiry_minutes,
    )

    secure_cookie, same_site = _cookie_security_flags()
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=secure_cookie,
        samesite=same_site,
        max_age=expires_in,
    )
    csrf_token = secrets.token_urlsafe(32)
    response.set_cookie(
        key="XSRF-TOKEN",
        value=csrf_token,
        httponly=False,
        secure=secure_cookie,
        samesite=same_site,
        max_age=expires_in,
    )
    request.state.csrf_token = csrf_token
    return {
        "token_type": "bearer",
        "expires_in": expires_in,
        "username": payload.username.strip(),
    }



@router.post(
    "/logout",
    response_model=AdminLogoutResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Missing, invalid or expired token."},
    },
    summary="Admin Logout",
    description="Revokes the active JWT access token on the server so it cannot be reused.",
)
def admin_logout(
    request: Request,
    response: Response,
    current_admin: AdminUserResponse = Depends(get_current_admin),
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    settings: Settings = Depends(get_settings),
) -> AdminLogoutResponse:
    """Revoke the current authentication token and clear auth cookies."""
    token_to_revoke = credentials.credentials if credentials else request.cookies.get("access_token")
    if token_to_revoke:
        revoke_token(
            token=token_to_revoke,
            secret_key=settings.admin_jwt_secret,
            algorithm=settings.admin_jwt_algorithm,
        )
    # Clear cookies set during login with matching security attributes
    secure_cookie, same_site = _cookie_security_flags()
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=secure_cookie,
        samesite=same_site,
    )
    response.delete_cookie(
        key="XSRF-TOKEN",
        httponly=False,
        secure=secure_cookie,
        samesite=same_site,
    )
    return AdminLogoutResponse(
        message="Successfully logged out.",
        success=True,
    )


@router.get(
    "/me",
    response_model=AdminUserResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Missing, invalid or expired token."},
    },
    summary="Current Admin Profile",
    description="Validates the current JWT bearer token and returns administrator identity.",
)
def get_admin_me(
    current_admin: AdminUserResponse = Depends(get_current_admin),
) -> AdminUserResponse:
    """Return the authenticated admin profile."""
    return current_admin

