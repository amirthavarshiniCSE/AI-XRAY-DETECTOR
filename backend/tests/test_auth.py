"""Registration, login, throttling and logout."""
from .helpers import database, register


def test_auth(ctx):
    client, settings = ctx
    headers, password = register(client)
    assert client.get("/api/auth/me", headers=headers).json()["data"]["email"] == "a@example.com"

    stored = database(settings).users.find_one()
    assert stored["password_hash"].startswith("$argon2id$") and password not in str(stored)

    body = {"name": "X Y", "email": "A@example.com", "password": password, "confirm_password": password}
    assert client.post("/api/auth/register", json=body).status_code == 409
    bad = client.post("/api/auth/register", json={**body, "email": "nope", "confirm_password": "x"})
    assert bad.status_code == 422 and password not in bad.text

    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer junk"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": password}).status_code == 200
    for _ in range(5):
        assert client.post("/api/auth/login", json={"email": "a@example.com", "password": "wrong"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "a@example.com", "password": password}).status_code == 429

    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/auth/me", headers=headers).status_code == 401
