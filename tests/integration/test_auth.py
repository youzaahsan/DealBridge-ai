from fastapi.testclient import TestClient
from app.core.config import settings

def test_user_registration_success(client: TestClient):
    payload = {
        "email": "new_user@example.com",
        "password": "ValidPassword123!",
        "full_name": "New Registered User",
        "city": "Lahore"
    }
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new_user@example.com"
    assert data["profile"]["full_name"] == "New Registered User"
    assert "password" not in data
    assert "hashed_password" not in data

def test_user_registration_duplicate_email(client: TestClient):
    payload = {
        "email": "duplicate@example.com",
        "password": "ValidPassword123!",
        "full_name": "First User"
    }
    res1 = client.post("/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/auth/register", json=payload)
    assert res2.status_code == 409
    assert "already exists" in res2.json()["detail"].lower()

def test_user_registration_weak_password(client: TestClient):
    payload = {
        "email": "weak@example.com",
        "password": "weak",
        "full_name": "Weak User"
    }
    res = client.post("/auth/register", json=payload)
    assert res.status_code == 422 or res.status_code == 400

def test_user_login_success(client: TestClient):
    # Register first
    reg_payload = {
        "email": "login_user@example.com",
        "password": "SecurePassword123!",
        "full_name": "Login User"
    }
    client.post("/auth/register", json=reg_payload)

    # Login
    login_payload = {
        "email": "login_user@example.com",
        "password": "SecurePassword123!"
    }
    res = client.post("/auth/login", json=login_payload)
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["email"] == "login_user@example.com"
    # Check HttpOnly cookie
    assert settings.COOKIE_NAME in res.cookies

def test_user_login_invalid_password(client: TestClient):
    login_payload = {
        "email": "login_user@example.com",
        "password": "WrongPassword999!"
    }
    res = client.post("/auth/login", json=login_payload)
    assert res.status_code == 401
