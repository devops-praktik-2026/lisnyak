"""Создание и чтение заказов."""

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import PositiveInt
from sqlalchemy import select
from sqlalchemy.orm import Session

from orders.accounts_client import get_accounts_client, require_account
from orders.db import get_session
from orders.models import Order
from orders.schemas import OrderCreate, OrderRead

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    session: Session = Depends(get_session),
    accounts: httpx.Client = Depends(get_accounts_client),
) -> Order:
    require_account(accounts, payload.account_id)
    order = Order(**payload.model_dump())
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: PositiveInt, session: Session = Depends(get_session)) -> Order:
    order = session.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"Заказ {order_id} не найден")
    return order


@router.get("", response_model=list[OrderRead])
def list_orders(
    account_id: PositiveInt,
    session: Session = Depends(get_session),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Order]:
    query = select(Order).where(Order.account_id == account_id).order_by(Order.id).limit(limit)
    return list(session.scalars(query))
