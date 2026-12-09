"""The four actors of the system and what each one may do.

This file is the single place that answers "who can do what". Routes ask for a
*permission* (`require_perm("view_customers")`), never for a list of role names, and the
navigation menu, the settings page and docs/roles-and-permissions.md are all built from the
same table. To change what a role may do, edit ROLES below and nothing else.
"""
from __future__ import annotations

from dataclasses import dataclass

# permission key -> what it allows (shown on the Settings page)
PERMISSIONS = {
    "view_dashboard": "See the portfolio dashboard and model status",
    "predict_single": "Score one customer by typing values into the form",
    "view_analytics": "See churn analytics charts and model quality",
    "manage_own_settings": "Change your own theme and password",
    "view_customers": "Browse customers and open a customer's risk factors",
    "batch_predict": "Score a CSV file of customers and download the result",
    "manage_retention": "See alerts and log retention actions (nothing is sent to customers)",
    "export_high_risk": "Download the high-risk customer list",
    "view_reports": "Read the monthly KPI report",
    "manage_data": "Upload data, choose features and train models",
    "run_scoring": "Run the portfolio scoring job",
    "configure_system": "Change the alert threshold",
    "manage_users": "Create users and switch accounts on or off",
    "view_audit": "Read the audit log",
}


@dataclass(frozen=True)
class Role:
    label: str
    summary: str  # one sentence: who this actor is
    scope: str  # which customers the actor sees
    permissions: frozenset[str]


_EVERYONE = {"view_dashboard", "predict_single", "view_analytics", "manage_own_settings"}

ROLES: dict[str, Role] = {
    "rm": Role(
        "Relationship manager",
        "Looks after customers and acts on churn alerts.",
        "Only the customers of their own branch.",
        frozenset(_EVERYONE | {"view_customers", "batch_predict", "manage_retention"}),
    ),
    "retention_manager": Role(
        "Retention manager",
        "Leads retention campaigns and reports on them.",
        "All branches.",
        frozenset(_EVERYONE | {"view_customers", "batch_predict", "manage_retention",
                               "export_high_risk", "view_reports"}),
    ),
    "executive": Role(
        "Executive",
        "Follows the churn KPIs. Read-only, no individual customer data.",
        "Aggregated figures only.",
        frozenset(_EVERYONE | {"view_reports"}),
    ),
    "admin": Role(
        "Administrator",
        "Runs the platform: data, models, scoring, users and settings.",
        "All branches.",
        frozenset(_EVERYONE | {"view_customers", "batch_predict", "manage_retention",
                               "export_high_risk", "view_reports", "manage_data", "run_scoring",
                               "configure_system", "manage_users", "view_audit"}),
    ),
}

# Order used in menus and tables (least to most powerful).
ROLE_ORDER = ("executive", "rm", "retention_manager", "admin")

assert all(p in PERMISSIONS for r in ROLES.values() for p in r.permissions), "unknown permission"


def can(role: str, permission: str) -> bool:
    return role in ROLES and permission in ROLES[role].permissions


def roles_for(permission: str) -> tuple[str, ...]:
    """Role keys that hold a permission, in ROLE_ORDER."""
    assert permission in PERMISSIONS, f"unknown permission: {permission}"
    return tuple(r for r in ROLE_ORDER if permission in ROLES[r].permissions)


def labels() -> dict[str, str]:
    return {key: role.label for key, role in ROLES.items()}


def matrix() -> list[dict]:
    """Rows for the permission table: one per permission, with the roles that hold it."""
    return [{"key": p, "text": text, "roles": list(roles_for(p))} for p, text in PERMISSIONS.items()]
