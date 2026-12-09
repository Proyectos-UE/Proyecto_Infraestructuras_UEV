"""Pruebas del cliente HTTP sin conexión a Internet."""
import requests
import pytest

from dashboard import client


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text
        self.ok = 200 <= status_code < 400

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


def test_get_products_success(monkeypatch):
    expected = {"items": [{"id": 1, "name": "Producto"}], "total": 1}
    monkeypatch.setattr(
        client.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(payload=expected),
    )

    result = client.TrendWatchClient("http://test-api").get_products()

    assert result == expected


@pytest.mark.parametrize(
    "exception, message",
    [
        (requests.ConnectionError(), "No se pudo conectar"),
        (requests.Timeout(), "ha tardado demasiado"),
    ],
)
def test_network_errors(monkeypatch, exception, message):
    def fail_request(*args, **kwargs):
        raise exception

    monkeypatch.setattr(client.requests, "get", fail_request)

    with pytest.raises(client.APIError, match=message):
        client.TrendWatchClient().get_products()


@pytest.mark.parametrize(
    "status, payload, expected_message",
    [
        (404, {"detail": "Product not found"}, "Product not found"),
        (429, {"detail": "Too many searches"}, "Too many searches"),
        (
            422,
            {"detail": [{"loc": ["query", "months"], "msg": "Input should be less than 240"}]},
            "query → months: Input should be less than 240",
        ),
        (422, {"detail": "The query must have at least 2 characters"},
         "The query must have at least 2 characters"),
    ],
)
def test_http_errors(monkeypatch, status, payload, expected_message):
    monkeypatch.setattr(
        client.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(status, payload),
    )

    with pytest.raises(client.APIError) as error:
        client.TrendWatchClient().search("test")

    assert error.value.status_code == status
    assert error.value.message == expected_message


def test_every_request_uses_timeout_and_public_get(monkeypatch):
    calls = []

    def fake_get(url, params=None, timeout=None):
        calls.append((url, params, timeout))
        return FakeResponse(payload={"ok": True})

    monkeypatch.setattr(client.requests, "get", fake_get)
    api = client.TrendWatchClient("http://test-api", timeout=7)
    api.get_rising(limit=5)

    assert calls[0][0] == "http://test-api/v1/rankings/rising"
    assert calls[0][1] == {"limit": 5}
    assert calls[0][2] == 7


def test_get_demand_uses_expected_public_endpoint_and_params(monkeypatch):
    calls = []
    expected = {"query": "freidora de aire", "source": "trends"}

    def fake_get(url, params=None, timeout=None):
        calls.append((url, params, timeout))
        return FakeResponse(payload=expected)

    monkeypatch.setattr(client.requests, "get", fake_get)
    api = client.TrendWatchClient("http://test-api", timeout=6)

    result = api.get_demand("freidora de aire", months=24, geo="ES")

    assert result == expected
    assert calls == [(
        "http://test-api/v1/demand",
        {"q": "freidora de aire", "months": 24, "geo": "ES"},
        6,
    )]
