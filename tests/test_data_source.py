"""Where the data came from, and starting over with empty data."""
import io

from app import db

from .conftest import client_for, make_df


def _upload(c, name="demo_customers.csv", n=300):
    body = make_df(n).to_csv(index=False).encode()
    return c.post("/api/data/upload", data={"file": (io.BytesIO(body), name)}, headers=c.h,
                  content_type="multipart/form-data")


def test_dashboard_says_nothing_is_loaded_on_a_fresh_install(fresh_app):
    d = client_for(fresh_app, "executive").get("/api/dashboard").get_json()
    assert d["kpis"]["total"] == 0 and d["data_source"] == {"name": None, "loaded_at": None}


def test_upload_records_the_file_name_and_everyone_sees_it(fresh_app):
    admin = client_for(fresh_app, "admin")
    assert _upload(admin).status_code == 200
    for who in ("admin", "executive", "rm_france"):
        src = client_for(fresh_app, who).get("/api/dashboard").get_json()["data_source"]
        assert src["name"] == "demo_customers.csv" and src["loaded_at"]
    info = admin.get("/api/data/source").get_json()
    assert info["customers"] == 300 and info["name"] == "demo_customers.csv"


def test_reset_needs_the_confirmation_word(fresh_app):
    admin = client_for(fresh_app, "admin")
    _upload(admin)
    assert admin.post("/api/data/reset", json={}, headers=admin.h).status_code == 400
    assert admin.post("/api/data/reset", json={"confirm": "yes"}, headers=admin.h).status_code == 400
    assert admin.get("/api/data/source").get_json()["customers"] == 300


def test_only_an_administrator_can_reset(fresh_app):
    for who in ("rm_france", "retention", "executive"):
        c = client_for(fresh_app, who)
        assert c.post("/api/data/reset", json={"confirm": "RESET"}, headers=c.h).status_code == 403


def test_reset_removes_customers_but_keeps_users_and_logs_it(fresh_app):
    admin = client_for(fresh_app, "admin")
    _upload(admin)
    conn = db.connect(fresh_app.config["DB_PATH"])
    users_before = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    res = admin.post("/api/data/reset", json={"confirm": "RESET"}, headers=admin.h)
    assert res.status_code == 200 and res.get_json()["customers"] == 300
    assert conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == users_before
    assert conn.execute("SELECT COUNT(*) FROM audit_log WHERE action = 'reset_data'").fetchone()[0] == 1
    assert admin.get("/api/data/source").get_json() == {"name": None, "loaded_at": None, "customers": 0}
    conn.close()
    assert _upload(admin, "second.csv", 120).status_code == 200  # loading again works after a reset
