"""Upload validation and the no-model case."""
from .fixtures import xray_bytes
from .helpers import PATIENT, drop, make_client, register, upload


def test_upload_validation(ctx):
    client, settings = ctx
    headers, _ = register(client)
    client.post("/api/patients", headers=headers, json=PATIENT)
    assert upload(client, headers, name="x.gif", mime="image/gif").status_code == 415
    assert upload(client, headers, data=b"hello").status_code == 422
    assert upload(client, headers, data=b"").status_code == 422
    assert upload(client, headers, data=b"0" * (1024 * 1024 + 10)).status_code == 413
    assert upload(client, headers, data=b"0" * (3 * 1024 * 1024)).status_code == 413
    assert upload(client, headers, data=xray_bytes(fmt="JPEG"), name="x.jpeg", mime="image/jpeg").status_code == 201


def test_without_model_no_result_is_created(tmp_path):
    client, settings = make_client(tmp_path, tmp_path / "empty")
    with client:
        headers, _ = register(client)
        client.post("/api/patients", headers=headers, json=PATIENT)
        assert client.get("/api/model/status", headers=headers).json()["data"]["ready"] is False
        r = upload(client, headers)
        assert r.status_code == 503 and r.json()["error"]["code"] == "model_unavailable"
        assert client.get("/api/history", headers=headers).json()["data"]["total"] == 0
    drop(settings)
