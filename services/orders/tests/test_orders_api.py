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
