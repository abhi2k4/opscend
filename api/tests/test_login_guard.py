"""Login rate limit and the default-password check at startup."""

import logging

import pytest

from app.core import login_guard
from app.core.config import DEFAULT_ADMIN_PASSWORD, get_settings
from tests.conftest import ADMIN


async def test_five_failed_sign_ins_lock_the_login(anon_client):
    wrong = {**ADMIN, "password": "wrong"}
    for _ in range(login_guard.MAX_FAILURES):
        assert (await anon_client.post("/api/auth/login", json=wrong)).status_code == 401

    locked = await anon_client.post("/api/auth/login", json=ADMIN)
    assert locked.status_code == 429
    assert int(locked.headers["retry-after"]) > 0
    assert "set-cookie" not in locked.headers


async def test_a_successful_sign_in_clears_earlier_failures(anon_client):
    wrong = {**ADMIN, "password": "wrong"}
    for _ in range(login_guard.MAX_FAILURES - 1):
        await anon_client.post("/api/auth/login", json=wrong)
    assert (await anon_client.post("/api/auth/login", json=ADMIN)).status_code == 200
    for _ in range(login_guard.MAX_FAILURES - 1):
        await anon_client.post("/api/auth/login", json=wrong)
    assert (await anon_client.post("/api/auth/login", json=ADMIN)).status_code == 200


def test_a_real_install_refuses_the_default_password(env):
    env.setenv("OPSCEND_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
    get_settings.cache_clear()
    with pytest.raises(RuntimeError, match="OPSCEND_ADMIN_PASSWORD"):
        login_guard.check_admin_password(get_settings())


def test_local_development_only_warns_about_the_default_password(env, caplog):
    env.setenv("OPSCEND_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
    env.setenv("OPSCEND_SECRET_KEY", "")
    get_settings.cache_clear()
    with caplog.at_level(logging.WARNING):
        login_guard.check_admin_password(get_settings())
    assert "default password" in caplog.text


def test_the_public_demo_has_no_password_to_check(env):
    env.setenv("OPSCEND_ADMIN_PASSWORD", DEFAULT_ADMIN_PASSWORD)
    env.setenv("OPSCEND_PUBLIC_DEMO", "1")
    get_settings.cache_clear()
    login_guard.check_admin_password(get_settings())
