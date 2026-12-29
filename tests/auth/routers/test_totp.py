import pytest
from fastapi import status
from fastapi.testclient import TestClient

from . import (
    TOTP_CODE,
    USER_PASSWORD,
)

pytestmark = pytest.mark.usefixtures("logged_in_user")


@pytest.mark.usefixtures("totp")
def test_totp(
    client: TestClient,
):
    response = client.get("/auth/totp")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "enabled": False,
        "verified": False,
        "num_recovery_codes": 0,
    }


@pytest.mark.parametrize(
    "password, status_code",
    [
        (USER_PASSWORD, status.HTTP_200_OK),
        ("", status.HTTP_401_UNAUTHORIZED),
    ],
)
def test_totp_create(
    client: TestClient,
    password: str,
    status_code: int,
):
    response = client.post(
        "/auth/totp",
        json={
            "password": password,
        },
    )
    assert response.status_code == status_code


@pytest.mark.usefixtures("totp_verified")
@pytest.mark.parametrize(
    "code, status_code",
    [
        (TOTP_CODE, status.HTTP_200_OK),
        ("", status.HTTP_401_UNAUTHORIZED),
    ],
)
def test_totp_create_existing(
    client: TestClient,
    code: str,
    status_code: int,
):
    response = client.post(
        "/auth/totp",
        json={
            "code": code,
        },
    )
    assert response.status_code == status_code


@pytest.mark.usefixtures("totp")
@pytest.mark.parametrize(
    "code, status_code",
    [
        (TOTP_CODE, status.HTTP_200_OK),
        ("", status.HTTP_401_UNAUTHORIZED),
    ],
)
def test_totp_verify(
    client: TestClient,
    code: str,
    status_code: int,
):
    response = client.post(
        "/auth/totp/verify",
        json={
            "code": code,
        },
    )
    assert response.status_code == status_code


@pytest.mark.usefixtures("totp_verified")
@pytest.mark.parametrize(
    "code, status_code",
    [
        (TOTP_CODE, status.HTTP_204_NO_CONTENT),
        ("", status.HTTP_401_UNAUTHORIZED),
    ],
)
def test_totp_delete(
    client: TestClient,
    code: str,
    status_code: int,
):
    response = client.delete(
        "/auth/totp",
        params={
            "code": code,
        },
    )
    assert response.status_code == status_code
