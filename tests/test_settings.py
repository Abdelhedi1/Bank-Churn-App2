"""Settings page: profile, theme choices, own-password change, role table."""
from html import unescape

import pytest

from app import roles

from .conftest import PASSWORD, client_for

USERS = {"rm": "rm_france", "retention_manager": "retention", "executive": "executive", "admin": "admin"}


@pytest.mark.parametrize("role", list(USERS))
def test_every_role_can_open_settings_and_sees_own_row_highlighted(env, role):
    res = client_for(env, USERS[role]).get("/settings")
    html = res.get_data(as_text=True)
    assert res.status_code == 200
    assert 'name="theme"' in html and f'<th class="me">{roles.ROLES[role].label}</th>' in html
    assert roles.ROLES[role].scope in html


def test_settings_needs_login(env):
    assert env.test_client().get("/settings").status_code == 302


def test_settings_is_in_menu_and_user_menu(env):
    html = client_for(env, "executive").get("/").get_data(as_text=True)
    assert html.count('href="/settings"') == 2  # sidebar and user menu


def test_role_table_on_settings_page_matches_roles_py(env):
    html = unescape(client_for(env, "admin").get("/settings").get_data(as_text=True))
    for text in roles.PERMISSIONS.values():
        assert text in html


def _login(app, username, password):
    c = app.test_client()
    with c.session_transaction() as sess:
        sess["csrf"] = "tok"
    return c.post("/login", data={"username": username, "password": password, "csrf_token": "tok"}).status_code


def test_change_password_end_to_end(env):
    c = client_for(env, "executive")
    new = "a-brand-new-password-1"
    assert c.post("/api/me/password", json={"current": PASSWORD, "new": new}, headers=c.h).status_code == 200
    assert _login(env, "executive", PASSWORD) == 200  # the old password is rejected (page shown again)
    assert _login(env, "executive", new) == 302
    admin = client_for(env, "admin")
    log = admin.get("/api/admin/audit?limit=200").get_json()
    assert any(r["action"] == "password_change" and r["user"] == "executive" for r in log["items"])


@pytest.mark.parametrize("payload,code", [
    ({"current": "wrong-password-here", "new": "a-brand-new-password-1"}, 403),
    ({"current": PASSWORD, "new": "short"}, 400),
    ({"current": PASSWORD, "new": PASSWORD}, 400),
])
def test_change_password_rejections(env, payload, code):
    c = client_for(env, "rm_france")
    assert c.post("/api/me/password", json=payload, headers=c.h).status_code == code
    # the old password still works
    assert _login(env, "rm_france", PASSWORD) == 302


def test_change_password_needs_csrf_token(env):
    c = client_for(env, "admin")
    assert c.post("/api/me/password", json={"current": PASSWORD, "new": "a-brand-new-password-1"}).status_code == 400
