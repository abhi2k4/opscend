"""Brute-force protection for the login, and the default-password check at startup.

Opscend is single user and runs one API process, so failed attempts are counted in
memory. Behind the web container every request may arrive from the same address; then
the limit acts as one shared cap, which is the safe side for a single login.
"""

import logging
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

from app.core.config import DEFAULT_ADMIN_PASSWORD, Settings

log = logging.getLogger(__name__)

MAX_FAILURES = 5
WINDOW_SECONDS = 15 * 60

_failures: dict[str, deque[float]] = defaultdict(deque)


def _key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _recent(key: str, now: float) -> deque[float]:
    attempts = _failures[key]
    while attempts and now - attempts[0] > WINDOW_SECONDS:
        attempts.popleft()
    return attempts


def check_allowed(request: Request) -> None:
    """Refuse with 429 once an address has failed MAX_FAILURES times in the window."""
    now = time.monotonic()
    attempts = _recent(_key(request), now)
    if len(attempts) >= MAX_FAILURES:
        wait = max(1, round(WINDOW_SECONDS - (now - attempts[0])))
        raise HTTPException(
            429,
            f"Too many failed sign-ins. Try again in {max(1, wait // 60)} min.",
            headers={"Retry-After": str(wait)},
        )


def record_failure(request: Request) -> None:
    key = _key(request)
    now = time.monotonic()
    _recent(key, now).append(now)
    log.warning("failed sign-in from %s", key)


def record_success(request: Request) -> None:
    _failures.pop(_key(request), None)


def reset() -> None:
    """For tests."""
    _failures.clear()


def check_admin_password(settings: Settings) -> None:
    """Refuse to start a real install that still uses the published default password.

    A set OPSCEND_SECRET_KEY marks a real install (Docker or a server); without one the
    API is in local development and only warns. The public demo has no login at all.
    """
    if settings.public_demo or settings.admin_password != DEFAULT_ADMIN_PASSWORD:
        return
    if settings.secret_key:
        raise RuntimeError(
            "OPSCEND_ADMIN_PASSWORD is still the default 'opscend-dev'. "
            "Set your own password in .env and start again."
        )
    log.warning(
        "Signing in with the default password 'opscend-dev'. Fine on your laptop; "
        "set OPSCEND_ADMIN_PASSWORD before anyone else can reach this API."
    )
