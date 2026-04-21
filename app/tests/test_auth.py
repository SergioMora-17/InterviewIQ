from app.core.enums import UserRole


def test_register_candidate(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ana Candidate",
            "email": "ana@example.com",
            "password": "StrongPass123!",
            "role": UserRole.candidate.value,
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["success"] is True
    assert payload["data"]["email"] == "ana@example.com"


def test_login_returns_token_pair(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": admin_user.email, "password": "Admin123!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["token_type"] == "bearer"
    assert payload["user"]["role"] == UserRole.admin.value
