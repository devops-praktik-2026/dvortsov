"""Проверка «жив ли сервис» и номера запущенной версии."""

from importlib.metadata import version

from fastapi.testclient import TestClient

from orders.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "orders"


def test_health_returns_installed_package_version():
    response = client.get("/health")

    assert response.json()["version"] == version("orders")
