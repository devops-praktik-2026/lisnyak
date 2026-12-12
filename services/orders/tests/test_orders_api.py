import pytest


def create(client, account_id=1):
    return client.post(
        "/orders", json={"account_id": account_id, "item": "Кофемолка", "quantity": 2}
    )


def test_create_order_returns_201(client):
    response = create(client)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["account_id"] == 1
    assert body["item"] == "Кофемолка"
    assert body["quantity"] == 2
    assert body["created_at"]


@pytest.mark.parametrize(
    "data",
    [
        {"account_id": 1, "item": "Кофемолка"},
        {"account_id": 1, "item": "Кофемолка", "quantity": 0},
    ],
)
def test_invalid_payload_returns_422(client, data):
    response = client.post("/orders", json=data)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]


def test_get_existing_and_missing_order(client):
    order = create(client).json()
    response = client.get(f"/orders/{order['id']}")
    assert response.status_code == 200
    assert response.json() == order
    missing = client.get("/orders/9999")
    assert missing.status_code == 404
    assert "9999" in missing.json()["detail"]


def test_list_orders_filters_and_limits(client):
    first = create(client, account_id=1).json()
    create(client, account_id=2)
    third = create(client, account_id=1).json()
    assert client.get("/orders", params={"account_id": 1}).json() == [first, third]
    assert client.get("/orders", params={"account_id": 1, "limit": 1}).json() == [first]
    empty = client.get("/orders", params={"account_id": 9999})
    assert empty.status_code == 200
    assert empty.json() == []
    assert client.get("/orders", params={"account_id": 1, "limit": 0}).status_code == 422


def test_create_order_with_delivery_note(client):
    order = {"account_id": 1, "item": "Кофемолка", "quantity": 2, "delivery_note": "После 18:00"}
    response = client.post("/orders", json=order)
    assert response.status_code == 201
    assert response.json()["delivery_note"] == order["delivery_note"]
