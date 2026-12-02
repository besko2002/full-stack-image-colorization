import io
import os
import tempfile

import pytest

# backend.app builds its global app at import time, so the environment has to be ready first:
# a throw-away SQLite database and no checkpoint (the grayscale fallback model is used).
_DB_DIR = tempfile.mkdtemp(prefix="colorization-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_DB_DIR, 'test.db')}"
os.environ["MODEL_CHECKPOINT"] = os.path.join(_DB_DIR, "missing.pth")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret-with-enough-length-0123456789")
os.environ.setdefault("SECRET_KEY", "test-secret")

from backend.app import app as flask_app  # noqa: E402


@pytest.fixture()
def client():
    flask_app.config.update(TESTING=True)
    with flask_app.test_client() as client:
        yield client


@pytest.fixture()
def token(client):
    email = f"user{os.urandom(4).hex()}@example.com"
    response = client.post(
        "/api/auth/register",
        json={"name": "Test User", "email": email, "password": "secret123"},
    )
    assert response.status_code == 201
    return response.get_json()["access_token"]


@pytest.fixture()
def png_bytes():
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("L", (32, 32), color=128).save(buffer, format="PNG")
    return buffer.getvalue()
