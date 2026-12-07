"""Request helpers shared by the API tests."""
import os
import uuid
from datetime import date

from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.core.config import Settings
from app.main import create_app

from .fixtures import xray_bytes

URI = os.environ.get("TEST_MONGODB_URI", "mongodb://localhost:27017")
PATIENT = {"patient_id": "P-001", "name": "Jane <b>& Doe", "age": 44, "gender": "", "email": "",
           "examination_date": date.today().isoformat()}


def make_client(tmp_path, model_dir):
    settings = Settings(
        _env_file=None, mongodb_uri=URI, mongodb_db=f"cxr_test_{uuid.uuid4().hex[:10]}",
        jwt_secret=uuid.uuid4().hex * 2, storage_dir=str(tmp_path / "storage"),
        model_dir=str(model_dir), max_upload_mb=1,
    )
    return TestClient(create_app(settings)), settings


def database(settings):
    return MongoClient(URI)[settings.mongodb_db]


def drop(settings):
    MongoClient(URI).drop_database(settings.mongodb_db)


def new_password() -> str:
    return "pass-" + uuid.uuid4().hex[:8] + "1a"


def bearer(response) -> dict:
    return {"Authorization": f"Bearer {response.json()['data']['access_token']}"}


def register(client, email="a@example.com"):
    password = new_password()
    r = client.post("/api/auth/register", json={
        "name": "Test User", "email": email, "password": password, "confirm_password": password})
    assert r.status_code == 201, r.text
    return bearer(r), password


def upload(client, headers, data=None, name="x.png", mime="image/png", patient_id="P-001", **extra):
    return client.post("/api/predict", headers=headers, data={"patient_id": patient_id, **extra},
                       files={"file": (name, data if data is not None else xray_bytes(), mime)})


def analyse(client, headers) -> dict:
    r = upload(client, headers)
    assert r.status_code == 201, r.text
    return r.json()["data"]
