"""End to end: analysis, ownership isolation and deletion."""
from .helpers import PATIENT, database, register, upload


def test_full_flow_isolation_and_deletion(ctx):
    client, settings = ctx
    alice, alice_password = register(client)
    bob, _ = register(client, "b@example.com")

    assert client.post("/api/patients", headers=alice, json=PATIENT).status_code == 201
    assert client.post("/api/patients", headers=alice, json=PATIENT).status_code == 409
    assert client.post("/api/patients", headers=alice, json={**PATIENT, "patient_id": "../x"}).status_code == 422
    assert client.get("/api/patients", headers=alice).json()["data"]["total"] == 1

    # Identity fields sent with the upload are ignored; the database wins.
    r = upload(client, alice, name="../../evil.png", patient_name="Forged")
    assert r.status_code == 201, r.text
    result = r.json()["data"]
    report = result["report_id"]
    assert result["patient_snapshot"]["name"] == PATIENT["name"]
    assert len(result["prediction_scores"]) == 3
    assert not list((settings.storage_path).rglob("evil*"))

    for kind in ("original", "heatmap", "overlay"):
        image = client.get(f"/api/reports/{report}/images/{kind}", headers=alice)
        assert image.status_code == 200 and image.content.startswith(b"\x89PNG")
    pdf = client.get(f"/api/reports/{report}/download", headers=alice)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    assert client.get("/api/history", headers=alice).json()["data"]["total"] == 1
    assert client.get("/api/history?patient_id=P-001", headers=alice).json()["data"]["total"] == 1

    # Another user gets nothing, and anonymous callers get nothing.
    for path in ("/api/patients/P-001", f"/api/reports/{report}", f"/api/reports/{report}/download",
                 f"/api/reports/{report}/images/original", "/api/history?patient_id=P-001"):
        assert client.get(path, headers=bob).status_code == 404, path
        assert client.get(path).status_code == 401, path
    assert client.delete(f"/api/reports/{report}", headers=bob).status_code == 404
    assert client.delete("/api/patients/P-001", headers=bob).status_code == 404
    assert upload(client, bob).status_code == 404
    assert client.get("/api/history", headers=bob).json()["data"]["total"] == 0

    # Editing the patient does not rewrite the earlier report.
    changes = {k: v for k, v in PATIENT.items() if k != "patient_id"} | {"age": 45}
    assert client.put("/api/patients/P-001", headers=alice, json=changes).json()["data"]["age"] == 45
    assert client.get(f"/api/reports/{report}", headers=alice).json()["data"]["patient_snapshot"]["age"] == 44

    assert client.delete("/api/patients/P-001", headers=alice).status_code == 200
    assert client.get(f"/api/reports/{report}", headers=alice).status_code == 404
    assert not list(settings.storage_path.rglob("*.pdf"))

    client.post("/api/patients", headers=alice, json=PATIENT)
    upload(client, alice)
    wrong = client.request("DELETE", "/api/auth/me", headers=alice, json={"password": "wrong"})
    assert wrong.status_code == 403
    gone = client.request("DELETE", "/api/auth/me", headers=alice, json={"password": alice_password})
    assert gone.status_code == 200
    db = database(settings)
    assert db.users.count_documents({}) == 1
    assert db.patients.count_documents({}) == 0 and db.predictions.count_documents({}) == 0
    assert not list(settings.storage_path.rglob("*.png"))
