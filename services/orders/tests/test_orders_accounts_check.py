"""Проверка клиента перед созданием заказа (карточка 1.5)."""

import httpx


def _account_answers(monkeypatch, status_code):
    def fake_get(url, **kwargs):
        return httpx.Response(status_code, json={}, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", fake_get)


def test_order_for_missing_account_returns_404(client, order_payload, monkeypatch):
    _account_answers(monkeypatch, 404)

    response = client.post("/orders", json=order_payload)

    assert response.status_code == 404
    assert str(order_payload["account_id"]) in response.json()["detail"]


def test_order_for_missing_account_is_not_saved(client, order_payload, monkeypatch):
    _account_answers(monkeypatch, 404)
    client.post("/orders", json=order_payload)

    response = client.get("/orders", params={"account_id": order_payload["account_id"]})

    assert response.json() == []


def test_order_for_existing_account_returns_201(client, order_payload):
    response = client.post("/orders", json=order_payload)

    assert response.status_code == 201


def test_accounts_service_is_asked_at_configured_address(client, order_payload, monkeypatch):
    from orders.config import settings

    seen = {}

    def fake_get(url, **kwargs):
        seen["url"] = url
        seen["timeout"] = kwargs.get("timeout")
        return httpx.Response(200, json={}, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", fake_get)

    client.post("/orders", json=order_payload)

    assert seen["url"] == f"{settings.accounts_url}/accounts/{order_payload['account_id']}"
    assert seen["timeout"] == settings.accounts_timeout_seconds
