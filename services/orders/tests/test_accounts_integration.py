import httpx
import pytest


@pytest.fixture(params=[404, 500, "timeout"])
def accounts_transport(request):
    def get_account(message):
        assert message.url.path == "/accounts/1"
        if request.param == "timeout":
            raise httpx.ReadTimeout("Сервис не ответил", request=message)
        return httpx.Response(request.param)

    return httpx.MockTransport(get_account)


def test_failed_account_check_does_not_create_order(client, request):
    order = {"account_id": 1, "item": "Кофемолка", "quantity": 2}
    response = client.post("/orders", json=order)
    status = 404 if request.node.callspec.params["accounts_transport"] == 404 else 503
    assert response.status_code == status
    assert client.get("/orders", params={"account_id": 1}).json() == []
