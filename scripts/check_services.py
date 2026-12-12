"""Сквозная проверка API с двумя работающими сервисами."""

import argparse
import json
from time import monotonic
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

ACCOUNTS = "http://127.0.0.1:8001"
ORDERS = "http://127.0.0.1:8002"


def request(url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    spec = Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urlopen(spec, timeout=4) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect-unavailable", action="store_true")
    args = parser.parse_args()
    order = {"account_id": 2147483647, "item": "Учебный заказ", "quantity": 2}
    if args.expect_unavailable:
        start = monotonic()
        status, _ = request(f"{ORDERS}/orders", order)
        elapsed = monotonic() - start
        assert status == 503 and elapsed < 3, (status, elapsed)
        print(f"Сервис клиентов остановлен: HTTP {status} за {elapsed:.3f} с.")
        return

    status, account = request(
        f"{ACCOUNTS}/accounts",
        {"name": "Учебный клиент", "email": f"test-{uuid4().hex}@example.com"},
    )
    assert status == 201, (status, account)
    status, missing = request(f"{ORDERS}/orders", order)
    assert status == 404, (status, missing)
    order["account_id"] = account["id"]
    status, created = request(f"{ORDERS}/orders", order)
    assert status == 201, (status, created)
    assert request(f"{ORDERS}/orders/{created['id']}") == (200, created)
    assert request(f"{ORDERS}/orders?account_id={account['id']}") == (200, [created])
    print("Клиент создан, отсутствие клиента даёт 404, заказ создаётся и читается.")


if __name__ == "__main__":
    main()
