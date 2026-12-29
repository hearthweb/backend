import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.registry.models.category import (
    Category,
    CategoryRead,
)
from tests.utils import compare_sorted, dump

pytestmark = pytest.mark.usefixtures("logged_in_user")


def test_registry_categories(
    client: TestClient,
    category: Category,
):
    response = client.get("/registry/categories")
    assert response.status_code == status.HTTP_200_OK
    assert compare_sorted(
        response.json(),
        [
            dump(CategoryRead, category),
        ],
        "id",
    )
