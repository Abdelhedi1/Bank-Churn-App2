"""Loading new customers scores them straight away when a model is active."""
import io
import time

from .conftest import client_for, make_df


def _upload(c, df, name="more_customers.csv"):
    return c.post("/api/data/upload", data={"file": (io.BytesIO(df.to_csv(index=False).encode()), name)},
                  headers=c.h, content_type="multipart/form-data")


def _jobs(c):
    return c.get("/api/admin/jobs").get_json()["items"]


def test_upload_with_a_model_starts_a_scoring_run(env):
    admin = client_for(env, "admin")
    before = len(_jobs(admin))
    new = make_df(60, seed=7)
    new["customer_id"] += 5_000_000  # new customers, not updates of existing ones
    new["churn"] = 0  # still active, so they are the ones that get scored
    res = _upload(admin, new)
    assert res.status_code == 200 and res.get_json()["scoring"] == "started"
    for _ in range(60):
        jobs = _jobs(admin)
        if len(jobs) > before and jobs[0]["status"] != "running":
            break
        time.sleep(0.5)
    assert jobs[0]["trigger"] == "after_upload" and jobs[0]["status"] == "done"
    assert jobs[0]["customers_scored"] >= 60


def test_upload_without_a_model_only_loads_the_data(fresh_app):
    admin = client_for(fresh_app, "admin")
    res = _upload(admin, make_df(120))
    assert res.status_code == 200 and res.get_json()["scoring"] == "no_model"
    assert admin.get("/api/admin/jobs").get_json()["items"] == []
