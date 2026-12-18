"""Точка входа сервиса заказов.

Запуск вручную:
    uvicorn orders.main:app --reload --port 8002
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version as package_version

from fastapi import FastAPI

from orders.api import router
from orders.config import settings
from orders.db import Base, engine
from orders.schemas import HealthRead


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Миграций у сервиса заказов нет (они появятся в карточке 4.4),
    # поэтому таблицы создаются при запуске.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="Сервис заказов",
    description="Хранит заказы клиентов: создать, получить, показать список клиента.",
    version=package_version("orders"),
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health", response_model=HealthRead, tags=["Служебное"], summary="Жив ли сервис")
def health() -> HealthRead:
    return HealthRead(
        status="ok",
        service=settings.service_name,
        version=package_version("orders"),
    )
