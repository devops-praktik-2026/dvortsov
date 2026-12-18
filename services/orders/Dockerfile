# Сборка образа сервиса заказов.
#
# Два этапа: на первом ставятся зависимости, на втором остаётся только
# результат. Приложение работает не от администратора, а зависимости ставятся
# раньше кода, поэтому правка одной строки не переустанавливает их заново.

# ---------- этап 1: собираем зависимости ----------
FROM python:3.12-slim AS builder

WORKDIR /build
COPY pyproject.toml ./
COPY orders ./orders
RUN pip install --no-cache-dir --prefix=/install .

# ---------- этап 2: собираем итоговый образ ----------
FROM python:3.12-slim

RUN useradd --create-home --uid 1000 app

COPY --from=builder /install /usr/local

# Каталог принадлежит пользователю app: сюда сервис пишет файл базы orders.db.
WORKDIR /app
RUN chown app:app /app
COPY orders ./orders

USER app
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=15s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"

CMD ["uvicorn", "orders.main:app", "--host", "0.0.0.0", "--port", "8000"]
