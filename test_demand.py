"""Tests de la demanda estimada (fuentes simuladas, sin Internet)."""
import datetime as dt

import search
from demand import estimate_demand


def serie(*valores):
    """Meses completos consecutivos con los valores indicados."""
    return [{"month": f"2025-{i:02d}", "value": float(v), "partial": False} for i, v in enumerate(valores, 1)]


def puntos(*valores):
    """Puntos (fecha, valor), uno por mes; el último cae en el mes en curso."""
    fecha, fechas = dt.date.today().replace(day=1), []
    for _ in valores:
        fechas.append(fecha)
        fecha = (fecha - dt.timedelta(days=1)).replace(day=1)
    return list(zip(reversed(fechas), valores))


def simular_trends(monkeypatch, datos):
    monkeypatch.setattr(search, "google_trends_series", lambda *a, **k: datos)


def bloqueado(*a, **k):
    raise search.SourceUnavailable("429")


def test_demanda_alta_y_al_alza():
    r = estimate_demand(serie(40, 40, 40, 80, 90, 100))
    assert (r["level"], r["trend"], r["demand_index"], r["change_pct"]) == ("high", "rising", 90.0, 125.0)


def test_demanda_baja_y_a_la_baja():
    r = estimate_demand(serie(100, 90, 80, 20, 20, 20))
    assert (r["level"], r["trend"]) == ("low", "falling")


def test_demanda_estable():
    r = estimate_demand(serie(50, 50, 50, 52, 52, 52))
    assert r["trend"] == "stable" and r["change_pct"] == 4.0


def test_el_mes_parcial_se_ignora():
    parcial = {"month": "2025-07", "value": 1000.0, "partial": True}
    r = estimate_demand(serie(10, 10, 10, 10, 10, 10) + [parcial])
    assert r["months_analyzed"] == 6 and r["demand_index"] == 100.0 and r["peak_month"] != "2025-07"


def test_media_anterior_cero_no_divide_por_cero():
    sube = estimate_demand(serie(0, 0, 0, 5, 5, 5))
    assert sube["change_pct"] is None and sube["trend"] == "rising"
    nada = estimate_demand(serie(0, 0, 0, 0, 0, 0))
    assert nada["change_pct"] is None and nada["trend"] == "stable" and nada["demand_index"] == 0


def test_mes_de_maximo_con_empate_gana_el_mas_reciente():
    assert estimate_demand(serie(10, 90, 10, 90, 10, 10))["peak_month"] == "2025-04"


def test_endpoint_devuelve_el_resumen_sin_clave(client, monkeypatch):
    simular_trends(monkeypatch, puntos(40, 40, 40, 80, 90, 100, 35))
    r = client.get("/v1/demand?q=freidora de aire")
    assert r.status_code == 200
    datos = r.json()
    assert datos["source"] == "trends" and datos["level"] == "high" and datos["trend"] == "rising"
    assert datos["months_analyzed"] == 6 and datos["partial_month_ignored"] is True
    assert len(datos["series"]) == 7 and datos["series"][-1]["partial"] is True


def test_endpoint_poco_historico_409(client, monkeypatch):
    simular_trends(monkeypatch, puntos(10, 20, 30))
    r = client.get("/v1/demand?q=padel")
    assert r.status_code == 409 and r.json()["detail"] == "Not enough history to estimate demand"


def test_endpoint_consulta_corta_422_con_texto(client):
    r = client.get("/v1/demand?q=a")
    assert r.status_code == 422 and r.json()["detail"] == "The query must have at least 2 characters"


def test_endpoint_months_invalido_422_con_lista(client):
    r = client.get("/v1/demand?q=padel&months=3")
    assert r.status_code == 422 and isinstance(r.json()["detail"], list)


def test_endpoint_sin_datos_404(client, monkeypatch):
    simular_trends(monkeypatch, [])
    monkeypatch.setattr(search, "wikipedia_daily", lambda *a, **k: [])
    assert client.get("/v1/demand?q=xyzxyzxyz").status_code == 404


def test_endpoint_fuente_bloqueada_503(client, monkeypatch):
    monkeypatch.setattr(search, "google_trends_series", bloqueado)
    monkeypatch.setattr(search, "wikipedia_daily", lambda *a, **k: [])
    assert client.get("/v1/demand?q=algo raro").status_code == 503
