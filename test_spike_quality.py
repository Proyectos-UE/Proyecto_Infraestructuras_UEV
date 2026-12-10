"""Regresiones de calidad del detector y procedencia de datos."""
from spike import analyze


def test_referencia_cero_no_inventa_porcentaje():
    result = analyze([0] * 28 + [20])
    assert result["growth"] is None
    assert result["is_spike"] is False
    assert result["z_score"] > 0


def test_referencia_cero_y_serie_plana():
    result = analyze([0] * 29)
    assert result["growth"] is None
    assert result["is_spike"] is False


def test_crecimiento_normal_no_cambia():
    result = analyze([100] * 28 + [200])
    assert result["growth"] == 1.0
    assert result["is_spike"] is True


def test_historico_insuficiente():
    assert analyze([1, 2]) is None


def test_origen_en_series_picos_y_ranking(client):
    products = client.get("/v1/products?limit=100").json()["items"]
    for product in products:
        pid = product["id"]
        series = client.get(f"/v1/products/{pid}/series")
        assert series.status_code == 200
        assert series.json()["source"] == product["source"]
        spike = client.get(f"/v1/products/{pid}/spike")
        if spike.status_code == 200:
            assert spike.json()["source"] == product["source"]
        else:
            assert spike.status_code == 409
    ranking = client.get("/v1/rankings/rising")
    assert ranking.status_code == 200
    for item in ranking.json():
        detail = client.get(f"/v1/products/{item['id']}").json()
        assert item["source"] == detail["source"]
        assert item["growth"] is not None
