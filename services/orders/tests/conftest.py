"""Общая подготовка для тестов сервиса заказов.

Каждый тест получает свою пустую базу данных в оперативной памяти.
Так тесты не зависят друг от друга и не требуют запущенного PostgreSQL.
"""

from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from orders.accounts_client import get_accounts_client
from orders.db import Base, get_session
from orders.main import app


@pytest.fixture
def accounts_transport():
    return httpx.MockTransport(lambda request: httpx.Response(200))


@pytest.fixture()
def client(accounts_transport) -> Iterator[TestClient]:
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

    def override_accounts_client() -> Iterator[httpx.Client]:
        with httpx.Client(base_url="http://accounts.test", transport=accounts_transport) as client:
            yield client

    app.dependency_overrides[get_accounts_client] = override_accounts_client
    app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_session)
        app.dependency_overrides.pop(get_accounts_client)
        engine.dispose()
