"""Tests for FastAPI CORS middleware configuration across production, localhost, error, and rejected origins."""

from __future__ import annotations

import pytest

from backend.tests.conftest import ASGITestClient

PRODUCTION_ORIGIN = "https://smartcollege-ai-frontend.onrender.com"
LOCALHOST_ORIGINS = [
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:5174",
    "http://localhost:5174",
]
UNAPPROVED_ORIGINS = [
    "https://evil.example.com",
    "https://smartcollege-ai-frontend.onrender.com.evil.com",
    "http://smartcollege-ai-frontend.onrender.com",
]


def test_cors_options_preflight_production_origin(client: ASGITestClient) -> None:
    """OPTIONS preflight from deployed frontend origin succeeds with required headers and credentials."""
    resp = client.options(
        "/api/admin/faqs",
        headers={
            "Origin": PRODUCTION_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type, Authorization, X-XSRF-TOKEN",
        },
    )

    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == PRODUCTION_ORIGIN
    assert resp.headers.get("access-control-allow-origin") != "*"
    assert resp.headers.get("access-control-allow-credentials") == "true"

    allowed_methods = {
        method.strip().upper()
        for method in resp.headers.get("access-control-allow-methods", "").split(",")
        if method.strip()
    }
    assert {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"}.issubset(allowed_methods)

    allowed_headers = {
        header.strip().lower()
        for header in resp.headers.get("access-control-allow-headers", "").split(",")
        if header.strip()
    }
    assert {"content-type", "authorization", "x-xsrf-token"}.issubset(allowed_headers)


def test_cors_get_health_and_colleges_from_production_origin(client: ASGITestClient) -> None:
    """GET /health and GET /api/colleges allow the production frontend origin with credentials."""
    for path in ("/health", "/api/colleges"):
        resp = client.get(path, headers={"Origin": PRODUCTION_ORIGIN})
        assert resp.status_code == 200
        assert resp.headers.get("access-control-allow-origin") == PRODUCTION_ORIGIN
        assert resp.headers.get("access-control-allow-origin") != "*"
        assert resp.headers.get("access-control-allow-credentials") == "true"


@pytest.mark.parametrize("origin", LOCALHOST_ORIGINS)
def test_cors_preserves_localhost_origins(client: ASGITestClient, origin: str) -> None:
    """Local development origins remain allowed for Vite dev servers."""
    resp = client.get("/health", headers={"Origin": origin})
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == origin
    assert resp.headers.get("access-control-allow-credentials") == "true"


@pytest.mark.parametrize("origin", UNAPPROVED_ORIGINS)
def test_cors_rejects_unapproved_origins(client: ASGITestClient, origin: str) -> None:
    """Unapproved origins fail CORS preflight and never receive Access-Control-Allow-Origin."""
    preflight_resp = client.options(
        "/api/colleges",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert preflight_resp.status_code == 400
    assert "access-control-allow-origin" not in preflight_resp.headers

    for path in ("/health", "/api/colleges"):
        resp = client.get(path, headers={"Origin": origin})
        assert resp.status_code == 200
        assert "access-control-allow-origin" not in resp.headers


def test_cors_headers_present_on_error_responses(client: ASGITestClient) -> None:
    """Error responses (401 domain auth error and 404) include CORS headers only for allowed origins."""
    unauth_resp = client.get("/api/admin/stats", headers={"Origin": PRODUCTION_ORIGIN})
    assert unauth_resp.status_code == 401
    assert unauth_resp.headers.get("access-control-allow-origin") == PRODUCTION_ORIGIN
    assert unauth_resp.headers.get("access-control-allow-credentials") == "true"

    not_found_resp = client.get("/api/does-not-exist", headers={"Origin": PRODUCTION_ORIGIN})
    assert not_found_resp.status_code == 404
    assert not_found_resp.headers.get("access-control-allow-origin") == PRODUCTION_ORIGIN
    assert not_found_resp.headers.get("access-control-allow-credentials") == "true"

    rejected_err_resp = client.get("/api/admin/stats", headers={"Origin": "https://evil.example.com"})
    assert rejected_err_resp.status_code == 401
    assert "access-control-allow-origin" not in rejected_err_resp.headers
