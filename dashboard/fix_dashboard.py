"""Correcciones locales para fix/Dashboard. No crea ramas ni hace commits/push."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
BRANCH = 'fix/Dashboard'


def replace(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f'No se encontró exactamente una coincidencia: {old[:100]!r}. No se ha escrito nada.')
    return text.replace(old, new, 1)


def prepare():
    app = (ROOT / 'dashboard/app.py').read_text(encoding='utf-8')
    app = replace(app, '"growth": float(42 - index * 2), "z_score": 2.4 - index * 0.1,',
                  '"growth": (42 - index * 2) / 100, "z_score": 2.4 - index * 0.1, "source": "demo",')
    app = replace(app, 'return {"id": product_id, "name": product["name"], "series": points}, True',
                  'return {"id": product_id, "name": product["name"], "source": "demo", "series": points}, True')
    app = replace(app, '''    complete_points = [point for point in series if not point["partial"]]
    recent_points = complete_points[-3:]
    previous_points = complete_points[-6:-3]
    recent = sum(point["value"] for point in recent_points) / len(recent_points)
    previous = (
        sum(point["value"] for point in previous_points) / len(previous_points)
        if previous_points else None
    )
    change = ((recent - previous) / previous * 100) if previous else None
    demand_index = (complete_points[-1] if complete_points else series[-1])["value"]
''', '''    complete_points = [point for point in series if not point["partial"]]
    if len(complete_points) < 6:
        raise APIError("Se necesitan al menos seis meses completos de histórico.", 409)
    recent = sum(point["value"] for point in complete_points[-3:]) / 3
    previous = sum(point["value"] for point in complete_points[-6:-3]) / 3
    top = max(point["value"] for point in complete_points)
    demand_index = round(recent / top * 100, 1) if top else 0.0
    change = round((recent - previous) / previous * 100, 1) if previous else None
    if change is None:
        trend = "rising" if recent > 0 else "stable"
    else:
        trend = "rising" if change >= 10 else "falling" if change <= -10 else "stable"
''')
    app = replace(app, '        "source": "trends",\n        "unit": "Índice relativo de Google Trends (0-100); no es el número de búsquedas.",',
                  '        "source": "simulated",\n        "unit": "Índice relativo simulado (0-100); no es el número de búsquedas.",')
    app = replace(app, '"level": "high" if demand_index >= 66 else "medium" if demand_index >= 33 else "low",',
                  '"level": "high" if demand_index >= 67 else "medium" if demand_index >= 34 else "low",')
    app = replace(app, '"trend": "rising" if change is not None and change > 5 else "falling" if change is not None and change < -5 else "stable",',
                  '"trend": trend,')
    app = replace(app, '"peak_month": max(complete_points or series, key=lambda point: point["value"])["month"],',
                  '"peak_month": max(reversed(complete_points), key=lambda point: point["value"])["month"],')
    app = replace(app, '''    if USE_MOCK_DEMAND:
        return mock_demand(query, months, geo), None
    try:
        return client.get_demand(query, months=months, geo=geo), None
''', '''    try:
        if USE_MOCK_DEMAND:
            return mock_demand(query, months, geo), None
        return client.get_demand(query, months=months, geo=geo), None
''')
    app = replace(app, 'st.title("📈 TrendWatch")', '''def format_percentage(value, factor=1):
    """Formatea un porcentaje o indica que no se puede calcular."""
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        return "No disponible"
    return f"{value * factor:+.1f}%"


def source_label(source):
    return {"demo": "Demostración", "simulated": "Simulada", "wikipedia": "Wikipedia",
            "trends": "Google Trends", "manual": "Manual"}.get(source, "Origen no confirmado")


st.title("📈 TrendWatch")''')
    start = app.index('    if submitted:\n')
    end = app.index('\nwith tab_rising:', start)
    old = app[start:end]
    if 'metric_cols[2].metric("Cambio", f\'{demand.get("change_pct", 0):+.1f}%\')' not in old:
        raise SystemExit('La sección de demanda ha cambiado. No se ha escrito nada.')
    new = '''    if submitted:
        if len(query.strip()) < 2:
            st.session_state["demand_result"] = (None, "Escribe al menos dos caracteres.")
        else:
            with st.spinner("Consultando la demanda..."):
                st.session_state["demand_result"] = load_demand(query.strip(), months, geo)

    demand, error = st.session_state.get("demand_result", (None, None))
    if error:
        st.error(error)
    elif demand:
        if demand.get("source") == "simulated":
            st.warning("MODO DEMOSTRACIÓN: estos valores son simulados.")
        st.write(f"**Resultado: {demand.get('query', '—')}**")
        if demand.get("unit"):
            st.caption(demand["unit"])
        if demand.get("note"):
            st.caption(demand["note"])
        metric_cols = st.columns(4)
        metric_cols[0].metric("Índice actual", demand.get("demand_index", "—"))
        metric_cols[1].metric("Nivel", LEVELS.get(demand.get("level"), "—"))
        metric_cols[2].metric("Cambio", format_percentage(demand.get("change_pct")))
        metric_cols[3].metric("Tendencia", TRENDS.get(demand.get("trend"), "—"))
        series = demand.get("series", [])
        if series:
            st.line_chart(
                [{"mes": point["month"], "índice": point["value"]} for point in series],
                x="mes", y="índice",
            )
        detail_cols = st.columns(3)
        detail_cols[0].metric("Media reciente", demand.get("recent_avg", "—"))
        detail_cols[1].metric("Media anterior", demand.get("previous_avg", "—"))
        detail_cols[2].metric("Mes de máximo", demand.get("peak_month", "—"))
        st.caption(
            f"Fuente: {source_label(demand.get('source'))} · "
            f"Periodo analizado: {demand.get('months_analyzed', len(series))} meses · "
            f"Geografía: {demand.get('geo') or 'Global'}"
        )

'''
    app = app[:start] + new + app[end:]
    app = replace(app, '''    if rising_are_demo:
        st.warning("Ranking de ejemplo: la API no está disponible.")
    if rising:
''', '''    if rising_are_demo:
        st.warning("Ranking de ejemplo: la API no está disponible.")
    if any(item.get("source") in ("demo", "simulated") for item in rising):
        st.warning("El ranking incluye datos de demostración o simulados. No son datos de mercado reales.")
    if any(item.get("source") is None for item in rising):
        st.warning("Hay productos cuyo origen no se ha podido confirmar.")
    if rising:
''')
    app = replace(app, '"Crecimiento (%)": round(item.get("growth", 0) * 100, 1),',
                  '"Crecimiento (%)": round(item["growth"] * 100, 1) if item.get("growth") is not None else None,\n                    "Fuente": source_label(item.get("source")),')
    app = replace(app, '[{"producto": item.get("name"), "crecimiento (%)": item.get("growth", 0) * 100} for item in rising],',
                  '[{"producto": item.get("name"), "crecimiento (%)": item["growth"] * 100} for item in rising if item.get("growth") is not None],')
    app = replace(app, '''        show_series_chart(series_data.get("series", []))
        spike, spike_is_error, spike_message = load_spike(selected_id)
''', '''        points = series_data.get("series", [])
        source = series_data.get("source")
        st.caption(f"Fuente: {source_label(source)}")
        if source in ("demo", "simulated"):
            st.warning("Este histórico es de demostración o simulado; no representa datos reales de mercado.")
        if points:
            st.caption(f"Último dato disponible: {points[-1]['date']}")
        show_series_chart(points)
        if series_are_demo:
            spike, spike_is_error, spike_message = None, False, "No se combina el histórico de ejemplo con un pico de otra fuente."
        else:
            spike, spike_is_error, spike_message = load_spike(selected_id)
''')
    app = replace(app, '''            if spike.get("is_spike"):
                st.warning("Se ha detectado un posible pico de interés.")
            else:
                st.success("No se detecta un pico de interés actualmente.")
''', '''            st.caption(f"Fuente del análisis: {source_label(spike.get('source'))}")
            if spike.get("growth") is None:
                st.info("No se puede confirmar un pico porcentual: la media de referencia es cero o no está disponible.")
            elif spike.get("is_spike"):
                st.warning("Se ha detectado un posible pico de interés en el último dato disponible.")
            else:
                st.success("No se detecta un pico de interés en el último dato disponible.")
''')
    app = replace(app, 'f"{spike_growth * 100:+.1f}%" if isinstance(spike_growth, (int, float)) else "?",',
                  'format_percentage(spike_growth, factor=100),')
    tests = '''"""Pruebas de regresión de Streamlit sin acceso a APIs reales."""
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
'''
    return {'dashboard/app.py': app, 'dashboard/test_dashboard_quality.py': tests}


def run():
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT, text=True).strip()
    if branch != BRANCH:
        raise SystemExit(f'Rama actual: {branch}. Cambia primero a {BRANCH}. No se ha escrito nada.')
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip():
        raise SystemExit('El árbol de trabajo no está limpio. Guarda tus cambios antes de ejecutar.')
    changes = prepare()
    for name, content in changes.items():
        compile(content, name, 'exec')
        if Path(name).name.startswith('test_') and (ROOT / name).exists():
            raise SystemExit(f'{name} ya existe. No se ha escrito nada.')
    for name, content in changes.items():
        (ROOT / name).write_text(content, encoding='utf-8')
        print(name)
    print('Correcciones locales listas. Revisa git diff y prueba el dashboard antes de subir.')


if __name__ == '__main__':
    run()
