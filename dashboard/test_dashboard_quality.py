"""Pruebas de regresión de Streamlit sin acceso a APIs reales."""
import sys
from pathlib import Path

import pytest

st = pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest
from dashboard import client as dashboard_client


class FakeClient:
    def __init__(self, *args, **kwargs):
        pass

    def get_products(self, **kwargs):
        return {"items": [{"id": 1, "name": "Prueba", "category": "test", "source": "demo"}]}

    def get_rising(self, **kwargs):
        return [{"id": 1, "name": "Prueba", "category": "test", "growth": 0.42,
                 "is_spike": False, "source": "demo"}]

    def get_series(self, *args, **kwargs):
        return {"id": 1, "name": "Prueba", "source": "demo", "series": [
            {"date": "2026-10-26", "value": 10}, {"date": "2026-10-27", "value": 20}]}

    def get_spike(self, *args, **kwargs):
        return {"growth": None, "is_spike": False, "last_value": 20,
                "baseline_mean": 0, "source": "demo"}

    def get_demand(self, query, **kwargs):
        return {"query": query, "source": "trends", "geo": "ES", "change_pct": None,
                "demand_index": 50, "level": "medium", "trend": "stable", "recent_avg": 10,
                "previous_avg": 0, "peak_month": "2026-10", "months_analyzed": 6,
                "series": [{"month": "2026-10", "value": 10}]}


def start_app(monkeypatch, mock=False):
    monkeypatch.setitem(sys.modules, "client", dashboard_client)
    monkeypatch.setattr(dashboard_client, "TrendWatchClient", FakeClient)
    monkeypatch.setenv("USE_MOCK_DEMAND", "true" if mock else "false")
    st.cache_data.clear()
    return AppTest.from_file(str(Path(__file__).with_name("app.py"))).run(timeout=20)


def test_datos_demo_identificados(monkeypatch):
    at = start_app(monkeypatch)
    assert not at.exception
    assert any("demostración" in warning.value.lower() for warning in at.warning)
    assert any("2026-10-27" in caption.value for caption in at.caption)
    assert any(metric.value == "No disponible" for metric in at.metric)


def test_cambio_nulo_y_resultado_persistente(monkeypatch):
    at = start_app(monkeypatch)
    at.text_input[0].set_value("Prueba")
    at.button[0].click().run(timeout=20)
    assert not at.exception
    assert at.session_state["demand_result"][0]["query"] == "Prueba"
    assert any(metric.label == "Cambio" and metric.value == "No disponible" for metric in at.metric)
    at.select_slider[0].set_value(60).run(timeout=20)
    assert not at.exception
    assert at.session_state["demand_result"][0]["query"] == "Prueba"


def test_demanda_mock_etiquetada(monkeypatch):
    at = start_app(monkeypatch, mock=True)
    at.text_input[0].set_value("Prueba")
    at.button[0].click().run(timeout=20)
    assert not at.exception
    assert at.session_state["demand_result"][0]["source"] == "simulated"
    assert any("MODO DEMOSTRACIÓN" in warning.value for warning in at.warning)
