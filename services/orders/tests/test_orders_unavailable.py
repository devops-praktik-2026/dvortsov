"""Что отвечает сервис заказов, когда сервис клиентов молчит (карточка 2.4)."""

import httpx
import pytest


@pytest.mark.parametrize("error", [httpx.ConnectError, httpx.ReadTimeout, httpx.ConnectTimeout])
def test_order_returns_503_when_accounts_is_unreachable(client, order_payload, monkeypatch, error):
    def fake_get(url, **kwargs):
        raise error("нет ответа")

    monkeypatch.setattr(httpx, "get", fake_get)

    response = client.post("/orders", json=order_payload)

    assert response.status_code == 503
    assert "не отвечает" in response.json()["detail"]
