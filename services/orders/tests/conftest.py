"""Общая подготовка для тестов сервиса заказов.

Каждый тест получает свою пустую базу данных в оперативной памяти.
"""

from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from orders.db import Base, get_session
from orders.main import app


@pytest.fixture()
def client() -> Iterator[TestClient]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_session() -> Iterator[Session]:
        with TestSession() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    # Без «with»: так не запускается создание таблиц в настоящей базе из main.py.
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


@pytest.fixture()
def order_payload() -> dict:
    return {"account_id": 1, "item": "Кофемолка", "quantity": 2}


@pytest.fixture(autouse=True)
def accounts_exists(monkeypatch):
    """По умолчанию «сервис клиентов» отвечает, что клиент есть.

    Тесты заказов не должны ходить по настоящей сети. Тесты, которым нужен
    другой ответ соседа, подменяют httpx.get у себя.
    """

    def fake_get(url, **kwargs):
        return httpx.Response(200, json={"id": 1}, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", fake_get)
