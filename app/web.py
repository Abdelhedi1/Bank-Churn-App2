"""HTML pages (design component C1: Dashboard & Reporting Web App)."""
from flask import Blueprint, g, render_template

from . import db, roles
from .auth import require_perm

bp = Blueprint("web", __name__)

# key, label, endpoint, permission needed (see app/roles.py)
NAV = [
    ("dashboard", "Dashboard", "web.dashboard", "view_dashboard"),
    ("prediction", "Customer Prediction", "web.prediction", "predict_single"),
    ("insights", "Customer Insights", "web.insights", "view_customers"),
    ("analytics", "Churn Analytics", "web.analytics", "view_analytics"),
    ("retention", "Retention Strategies", "web.retention", "manage_retention"),
    ("data", "Data & Upload", "web.data", "manage_data"),
    ("admin", "Administration", "web.admin", "manage_users"),
    ("settings", "Settings", "web.settings", "manage_own_settings"),
]


@bp.app_context_processor
def shell():
    user = g.get("user")
    if not user:
        return {"nav": [], "unread_alerts": 0}
    conn = db.get_db()
    if not roles.can(user["role"], "manage_retention"):
        n = 0
    elif user["role"] == "rm":  # a relationship manager only sees alerts of their own customers
        n = conn.execute("SELECT COUNT(*) FROM alerts WHERE status='new' AND rm_id=?", (user["id"],)).fetchone()[0]
    else:
        n = conn.execute("SELECT COUNT(*) FROM alerts WHERE status='new'").fetchone()[0]
    return {"nav": [x for x in NAV if roles.can(user["role"], x[3])], "unread_alerts": n,
            "role_info": roles.ROLES.get(user["role"]), "can": lambda perm: roles.can(user["role"], perm)}


@bp.get("/")
@require_perm("view_dashboard")
def dashboard():
    return render_template("dashboard.html", page="dashboard")


@bp.get("/prediction")
@require_perm("predict_single")
def prediction():
    return render_template("prediction.html", page="prediction")


@bp.get("/insights")
@require_perm("view_customers")
def insights():
    return render_template("insights.html", page="insights")


@bp.get("/analytics")
@require_perm("view_analytics")
def analytics():
    return render_template("analytics.html", page="analytics")


@bp.get("/retention")
@require_perm("manage_retention")
def retention():
    return render_template("retention.html", page="retention")


@bp.get("/data")
@require_perm("manage_data")
def data():
    return render_template("data.html", page="data")


@bp.get("/admin")
@require_perm("manage_users")
def admin():
    return render_template("admin.html", page="admin")


@bp.get("/settings")
@require_perm("manage_own_settings")
def settings():
    return render_template("settings.html", page="settings", role_order=roles.ROLE_ORDER,
                           roles=roles.ROLES, matrix=roles.matrix())
