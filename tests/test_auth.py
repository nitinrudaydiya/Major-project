from tests.conftest import auth_headers


def test_customer_registration_login_and_password_reset(client):
    reg = client.post(
        "/api/v1/auth/register/customer",
        json={
            "full_name": "Priya Menon",
            "email": "priya.test@localfix.com",
            "phone": "9876501122",
            "password": "Password123",
            "preferred_city": "Bengaluru",
        },
    )
    assert reg.status_code == 201, reg.text
    data = reg.json()
    assert data["user"]["role"] == "customer"
    assert data["access_token"]

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register/customer",
        json={
            "full_name": "Priya Two",
            "email": "priya.test@localfix.com",
            "phone": "9876501123",
            "password": "Password123",
        },
    )
    assert dup.status_code == 409

    # Forgot password + reset
    forgot = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "priya.test@localfix.com"},
    )
    assert forgot.status_code == 200
    token = forgot.json()["reset_token_preview"]
    assert token

    reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": token, "new_password": "NewPassword123"},
    )
    assert reset.status_code == 200

    # Login with new password
    headers = auth_headers(client, "priya.test@localfix.com", "NewPassword123")
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "priya.test@localfix.com"
