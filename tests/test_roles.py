"""The role table in app/roles.py is the single source of truth: routes, menu and docs must follow it."""
import re
from html import escape as html_escape
from pathlib import Path

import pytest

from app import roles, web

from .conftest import client_for

USERS = {"rm": "rm_france", "retention_manager": "retention", "executive": "executive", "admin": "admin"}
PAGES = {"/": "view_dashboard", "/prediction": "predict_single", "/insights": "view_customers",
         "/analytics": "view_analytics", "/retention": "manage_retention", "/data": "manage_data",
         "/admin": "manage_users"}


def test_every_permission_is_held_by_at_least_one_role_and_roles_are_distinct():
    for perm in roles.PERMISSIONS:
        assert roles.roles_for(perm), perm
    sets = [roles.ROLES[r].permissions for r in roles.ROLES]
    assert len(set(sets)) == len(sets)  # no two actors are the same


def test_executive_is_read_only_and_never_sees_customers():
    ex = roles.ROLES["executive"].permissions
    assert not ex & {"view_customers", "batch_predict", "manage_retention", "manage_data", "manage_users"}


def test_only_admin_holds_platform_permissions():
    for perm in ("manage_data", "run_scoring", "configure_system", "manage_users", "view_audit"):
        assert roles.roles_for(perm) == ("admin",)


@pytest.mark.parametrize("role", list(USERS))
def test_pages_follow_the_permission_table(env, role):
    c = client_for(env, USERS[role])
    for url, perm in PAGES.items():
        assert c.get(url).status_code == (200 if roles.can(role, perm) else 403), (role, url)


@pytest.mark.parametrize("role", list(USERS))
def test_menu_shows_exactly_the_allowed_pages(env, role):
    html = client_for(env, USERS[role]).get("/").get_data(as_text=True)
    for key, label, _endpoint, perm in web.NAV:
        assert (html_escape(label) in html) == roles.can(role, perm), (role, label)


@pytest.mark.parametrize("role", list(USERS))
def test_dashboard_names_the_actor(env, role):
    html = client_for(env, USERS[role]).get("/").get_data(as_text=True)
    assert "Signed in as" in html and roles.ROLES[role].scope in html


def test_docs_table_matches_roles_py():
    text = Path("docs/roles-and-permissions.md").read_text(encoding="utf-8")
    for perm, desc in roles.PERMISSIONS.items():
        row = re.search(rf"\| `{perm}` \| {re.escape(desc)} \|(.*)\|", text)
        assert row, perm
        cells = [c.strip() for c in row.group(1).split("|")]
        assert cells == ["yes" if roles.can(r, perm) else "-" for r in roles.ROLE_ORDER], perm
