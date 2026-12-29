import pytest
from fastapi import status
from fastapi.testclient import TestClient

from . import (
    TOTP_CODE,
    USER_EMAIL,
    USER_PASSWORD,
)


@pytest.mark.usefixtures("totp")
def test_sessions_login_totp(
    client: TestClient,
):
    response = client.post(
        "/auth/sessions/login",
        json={
            "email": USER_EMAIL,
            "password": USER_PASSWORD,
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("status", "success")


@pytest.mark.usefixtures("totp_verified")
@pytest.mark.parametrize(
    "code, status_code",
    [
        (TOTP_CODE, status.HTTP_200_OK),
        ("", status.HTTP_401_UNAUTHORIZED),
    ],
)
def test_sessions_login_totp_verified(
    client: TestClient,
    code: str,
    status_code: int,
):
    response = client.post(
        "/auth/sessions/login",
        json={
            "email": USER_EMAIL,
            "password": USER_PASSWORD,
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("status", "totp_required")
    response = client.post(
        "/auth/sessions/login/totp",
        json={
            "code": code,
        },
    )
    assert response.status_code == status_code


def test_sessions_login_totp_recovery(
    client: TestClient,
    recovery_code: str,
):
    response = client.post(
        "/auth/sessions/login",
        json={
            "email": USER_EMAIL,
            "password": USER_PASSWORD,
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json().get("status", "totp_required")
    response = client.post(
        "/auth/sessions/login/totp/recovery",
        json={
            "code": recovery_code,
        },
    )
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.usefixtures("logged_in_user")
def test_sessions_logout(
    client: TestClient,
):
    response = client.post("/auth/sessions/logout")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    response = client.get("/auth/users/me")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
