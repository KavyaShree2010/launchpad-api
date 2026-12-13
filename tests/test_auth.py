from app.models import User


def test_register_creates_user_with_hashed_password(client, app):
    res = client.post(
        "/api/v1/auth/register", json={"username": "kavya", "password": "password-123"}
    )
    assert res.status_code == 201
    assert res.get_json()["username"] == "kavya"
    assert "password" not in str(res.get_json())

    user = User.query.filter_by(username="kavya").one()
    assert user.password_hash != "password-123"
    assert user.check_password("password-123")


def test_register_rejects_duplicate_username(client):
    body = {"username": "kavya", "password": "password-123"}
    client.post("/api/v1/auth/register", json=body)
    res = client.post("/api/v1/auth/register", json=body)
    assert res.status_code == 409
    assert res.get_json()["error"]["code"] == "conflict"


def test_register_validates_input(client):
    res = client.post("/api/v1/auth/register", json={"username": "a!", "password": "short"})
    assert res.status_code == 422
    details = res.get_json()["error"]["details"]
    assert "username" in details and "password" in details


def test_register_rejects_non_json(client):
    res = client.post("/api/v1/auth/register", data="not json")
    assert res.status_code == 400


def test_login_success_returns_token(client):
    client.post("/api/v1/auth/register", json={"username": "kavya", "password": "password-123"})
    res = client.post("/api/v1/auth/login", json={"username": "kavya", "password": "password-123"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["token_type"] == "Bearer" and body["access_token"]


def test_login_wrong_password_and_unknown_user_look_the_same(client):
    client.post("/api/v1/auth/register", json={"username": "kavya", "password": "password-123"})
    wrong = client.post("/api/v1/auth/login", json={"username": "kavya", "password": "nope-nope"})
    unknown = client.post("/api/v1/auth/login", json={"username": "ghost", "password": "nope-nope"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.get_json() == unknown.get_json()


def test_me_requires_token(client):
    assert client.get("/api/v1/auth/me").status_code == 401


def test_me_returns_current_user(client, auth):
    res = client.get("/api/v1/auth/me", headers=auth)
    assert res.status_code == 200
    assert res.get_json()["username"] == "kavya"


def test_invalid_token_is_rejected(client):
    res = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert res.status_code == 401
