"""Profile, password, activity log and patient search."""
from .helpers import PATIENT, analyse, bearer, new_password, register


def test_profile_and_password(user):
    client, _, headers, password = user
    r = client.put("/api/account/profile", headers=headers, json={"name": "  New   Name "})
    assert r.json()["data"]["name"] == "New Name"

    fresh = new_password()
    body = {"current_password": "wrong", "new_password": fresh, "confirm_password": fresh}
    assert client.put("/api/account/password", headers=headers, json=body).status_code == 403
    changed = client.put("/api/account/password", headers=headers, json={**body, "current_password": password})
    assert changed.status_code == 200, changed.text
    assert client.get("/api/auth/me", headers=headers).status_code == 401  # old token revoked
    assert client.get("/api/auth/me", headers=bearer(changed)).status_code == 200
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": fresh}).status_code == 200


def test_activity_log_holds_no_patient_details(user):
    client, _, headers, _ = user
    report = analyse(client, headers)["report_id"]
    client.get(f"/api/reports/{report}", headers=headers)
    client.get(f"/api/reports/{report}/download", headers=headers)
    data = client.get("/api/account/activity", headers=headers).json()["data"]
    actions = {e["action"] for e in data["items"]}
    assert {"account.registered", "patient.created", "analysis.created", "report.viewed",
            "report.downloaded"} <= actions
    assert "Jane" not in str(data)
    other, _ = register(client, "b@example.com")
    assert client.get("/api/account/activity", headers=other).json()["data"]["total"] == 1


def test_patient_search_is_literal_and_scoped(user):
    client, _, headers, _ = user
    client.post("/api/patients", headers=headers, json={**PATIENT, "patient_id": "Z-9", "name": "Ravi Kumar"})
    search = lambda text, h=headers: client.get("/api/patients", headers=h, params={"search": text}).json()["data"]
    assert [p["patient_id"] for p in search("ravi")["items"]] == ["Z-9"]
    assert search(".*")["total"] == 0
    assert search("")["total"] == 2
    other, _ = register(client, "b@example.com")
    assert search("ravi", other)["total"] == 0
