"""Тесты связки: настоящие сервисы клиентов и заказов (карточки 2.3 и 2.4).

Запускаются только при RUN_INTEGRATION=1, когда система поднята командой
`make up`. В обычный `make test` не входят:

    PowerShell:  $env:RUN_INTEGRATION=1; pytest tests/integration -o addopts=""
    Linux/macOS: RUN_INTEGRATION=1 pytest tests/integration -o addopts=""
"""

import os
import subprocess
import time
import uuid

import httpx
import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("RUN_INTEGRATION"),
    reason="нужна запущенная система: make up и RUN_INTEGRATION=1",
)

ACCOUNTS = os.environ.get("ACCOUNTS_BASE_URL", "http://localhost:8001")
ORDERS = os.environ.get("ORDERS_BASE_URL", "http://localhost:8002")


def _new_account() -> int:
    payload = {"name": "Тест Связки", "email": f"{uuid.uuid4().hex}@example.com"}
    response = httpx.post(f"{ACCOUNTS}/accounts", json=payload, timeout=10)
    assert response.status_code == 201
    return response.json()["id"]


def _wait_accounts_back() -> None:
    for _ in range(30):
        try:
            if httpx.get(f"{ACCOUNTS}/health", timeout=2).status_code == 200:
                return
        except httpx.RequestError:
            pass
        time.sleep(1)
    pytest.fail("сервис клиентов не вернулся после запуска")


def test_order_is_created_end_to_end():
    account_id = _new_account()

    response = httpx.post(
        f"{ORDERS}/orders",
        json={"account_id": account_id, "item": "Кофемолка", "quantity": 2},
        timeout=10,
    )

    assert response.status_code == 201
    assert response.json()["account_id"] == account_id


def test_order_for_unknown_account_returns_404():
    response = httpx.post(
        f"{ORDERS}/orders",
        json={"account_id": 99999999, "item": "Кофемолка", "quantity": 1},
        timeout=10,
    )

    assert response.status_code == 404


def test_order_returns_503_quickly_when_accounts_is_stopped():
    account_id = _new_account()
    subprocess.run(["docker", "compose", "stop", "accounts"], check=True)
    try:
        started = time.monotonic()
        response = httpx.post(
            f"{ORDERS}/orders",
            json={"account_id": account_id, "item": "Кофемолка", "quantity": 1},
            timeout=15,
        )
        elapsed = time.monotonic() - started
    finally:
        subprocess.run(["docker", "compose", "start", "accounts"], check=True)
        _wait_accounts_back()

    assert response.status_code == 503
    assert elapsed < 3
