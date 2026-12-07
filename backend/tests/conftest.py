"""Shared fixtures. API tests need a real MongoDB (set TEST_MONGODB_URI)."""
import pytest

from .fixtures import write_model_dir
from .helpers import PATIENT, drop, make_client, register


@pytest.fixture(scope="session")
def model_dir(tmp_path_factory):
    return write_model_dir(tmp_path_factory.mktemp("model"))


@pytest.fixture
def ctx(tmp_path, model_dir):
    client, settings = make_client(tmp_path, model_dir)
    with client:
        yield client, settings
    drop(settings)


@pytest.fixture
def user(ctx):
    """A signed-in user with one patient: (client, settings, headers, password)."""
    client, settings = ctx
    headers, password = register(client)
    assert client.post("/api/patients", headers=headers, json=PATIENT).status_code == 201
    return client, settings, headers, password
