import io


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "API Working"


def test_register_then_login(client):
    payload = {"name": "Login User", "email": "login.user@example.com", "password": "secret123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201

    response = client.post(
        "/api/auth/login", json={"email": payload["email"], "password": payload["password"]}
    )
    assert response.status_code == 200
    assert response.get_json()["access_token"]


def test_login_rejects_wrong_password(client):
    payload = {"name": "Wrong Pass", "email": "wrong.pass@example.com", "password": "secret123"}
    client.post("/api/auth/register", json=payload)

    response = client.post(
        "/api/auth/login", json={"email": payload["email"], "password": "not-the-password"}
    )
    assert response.status_code == 401


def test_register_validates_input(client):
    response = client.post(
        "/api/auth/register", json={"name": "Short", "email": "short@example.com", "password": "123"}
    )
    assert response.status_code == 400


def test_upload_requires_authentication(client, png_bytes):
    response = client.post(
        "/api/images/upload",
        data={"image": (io.BytesIO(png_bytes), "photo.png")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 401


def test_upload_rejects_non_images(client, token):
    response = client.post(
        "/api/images/upload",
        data={"image": (io.BytesIO(b"not an image"), "photo.png")},
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 400


def test_upload_colorizes_with_fallback_model(client, token, png_bytes):
    response = client.post(
        "/api/images/upload",
        data={"image": (io.BytesIO(png_bytes), "photo.png")},
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    image = response.get_json()["image"]
    assert image["status"] == "completed"

    history = client.get("/api/images/my-history", headers={"Authorization": f"Bearer {token}"})
    assert history.status_code == 200
