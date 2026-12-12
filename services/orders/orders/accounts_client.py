"""Проверка существования клиента перед записью заказа."""

from collections.abc import Iterator

import httpx
from fastapi import HTTPException

from orders.config import settings


def get_accounts_client() -> Iterator[httpx.Client]:
    with httpx.Client(
        base_url=settings.accounts_url,
        timeout=settings.accounts_timeout_seconds,
        trust_env=False,
    ) as client:
        yield client


def require_account(client: httpx.Client, account_id: int) -> None:
    try:
        response = client.get(f"/accounts/{account_id}")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Сервис клиентов недоступен") from None
    if response.status_code == 404:
        raise HTTPException(status_code=404, detail=f"Клиент {account_id} не найден")
    if response.status_code != 200:
        raise HTTPException(status_code=503, detail="Сервис клиентов недоступен")
