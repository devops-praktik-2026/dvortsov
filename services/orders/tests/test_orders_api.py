"""Тесты запросов к сервису заказов."""

import pytest


def test_create_order_returns_201(client, order_payload):
    response = client.post("/orders", json=order_payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["account_id"] == order_payload["account_id"]
    assert body["item"] == order_payload["item"]
    assert body["quantity"] == order_payload["quantity"]
    assert body["created_at"]


@pytest.mark.parametrize(
    "broken_field",
    [
        {"quantity": 0},
        {"quantity": -5},
        {"item": ""},
        {"account_id": "не-число"},
    ],
)
def test_invalid_payload_returns_422(client, order_payload, broken_field):
    payload = order_payload | broken_field

    response = client.post("/orders", json=payload)

    assert response.status_code == 422


def test_missing_field_returns_422(client, order_payload):
    del order_payload["item"]

    response = client.post("/orders", json=order_payload)

    assert response.status_code == 422


def test_read_created_order(client, order_payload):
    created = client.post("/orders", json=order_payload).json()

    response = client.get(f"/orders/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_read_missing_order_returns_404_with_number(client):
    response = client.get("/orders/99999")

    assert response.status_code == 404
    assert "99999" in response.json()["detail"]


def test_list_returns_only_orders_of_that_account(client, order_payload):
    client.post("/orders", json=order_payload | {"account_id": 1, "item": "Чай"})
    client.post("/orders", json=order_payload | {"account_id": 2, "item": "Кофе"})
    client.post("/orders", json=order_payload | {"account_id": 1, "item": "Сахар"})

    response = client.get("/orders", params={"account_id": 1})

    assert response.status_code == 200
    assert [item["item"] for item in response.json()] == ["Чай", "Сахар"]


def test_list_for_account_without_orders_is_empty_200(client):
    response = client.get("/orders", params={"account_id": 42})

    assert response.status_code == 200
    assert response.json() == []


def test_list_supports_limit_and_offset(client, order_payload):
    for number in range(5):
        client.post("/orders", json=order_payload | {"item": f"Товар {number}"})

    response = client.get("/orders", params={"account_id": 1, "limit": 2, "offset": 1})

    assert [item["item"] for item in response.json()] == ["Товар 1", "Товар 2"]


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"account_id": 1, "limit": 0},
        {"account_id": 1, "limit": 201},
        {"account_id": 1, "offset": -1},
    ],
)
def test_list_invalid_params_return_422(client, params):
    response = client.get("/orders", params=params)

    assert response.status_code == 422
