"""Dashboard Streamlit de TrendWatch.

Consume únicamente endpoints públicos de lectura de la API.
Los datos de ejemplo se muestran claramente identificados cuando la API no está disponible.
"""
from __future__ import annotations

import math
import os
from datetime import date, timedelta
from typing import Any

import streamlit as st

from client import APIError, TrendWatchClient


st.set_page_config(
    page_title="TrendWatch | Panel de tendencias",
    page_icon="📈",
    layout="wide",
)

API_URL = os.getenv("API_URL", "http://localhost:8000")
USE_MOCK_DEMAND = os.getenv("USE_MOCK_DEMAND", "false").strip().lower() == "true"
client = TrendWatchClient(API_URL)

# Etiquetas en español para los valores de nivel y tendencia que devuelve /v1/demand
LEVELS = {"low": "Baja", "medium": "Media", "high": "Alta"}
TRENDS = {"rising": "Al alza", "stable": "Estable", "falling": "A la baja"}

# Catálogo ilustrativo: no se presenta como información en tiempo real.
DEMO_PRODUCTS = [
    {"id": 1, "name": "Freidora de aire", "category": "hogar"},
    {"id": 2, "name": "Aspiradora robótica", "category": "hogar"},
    {"id": 3, "name": "Domótica", "category": "hogar"},
    {"id": 4, "name": "Altavoz inteligente", "category": "hogar"},
    {"id": 5, "name": "Reloj inteligente", "category": "tecnologia"},
    {"id": 6, "name": "Realidad virtual", "category": "tecnologia"},
    {"id": 7, "name": "Impresión 3D", "category": "tecnologia"},
    {"id": 8, "name": "Inteligencia artificial", "category": "tecnologia"},
    {"id": 9, "name": "Tarjeta gráfica", "category": "tecnologia"},
    {"id": 10, "name": "Patinete eléctrico", "category": "movilidad"},
    {"id": 11, "name": "Bicicleta eléctrica", "category": "movilidad"},
    {"id": 12, "name": "Vehículo eléctrico", "category": "movilidad"},
    {"id": 13, "name": "Vehículo autónomo", "category": "movilidad"},
    {"id": 14, "name": "Pulsera de actividad", "category": "salud"},
    {"id": 15, "name": "Ayuno intermitente", "category": "salud"},
    {"id": 16, "name": "Creatina", "category": "salud"},
    {"id": 17, "name": "Kombucha", "category": "alimentacion"},
    {"id": 18, "name": "Pickleball", "category": "deporte"},
    {"id": 19, "name": "Pádel", "category": "deporte"},
    {"id": 20, "name": "Videoconsola", "category": "ocio"},
]


@st.cache_data(ttl=300, show_spinner=False)
def load_products() -> tuple[list[dict[str, Any]], bool]:
    try:
        payload = client.get_products(limit=100)
        return payload.get("items", []), False
    except (APIError, ValueError, TypeError):
        return DEMO_PRODUCTS, True


@st.cache_data(ttl=300, show_spinner=False)
def load_rising() -> tuple[list[dict[str, Any]], bool]:
    try:
        return client.get_rising(limit=10), False
    except (APIError, ValueError, TypeError):
        demo = [
            {"id": item["id"], "name": item["name"], "category": item["category"],
             "growth": float(42 - index * 2), "z_score": 2.4 - index * 0.1,
             "is_spike": index < 3}
            for index, item in enumerate(DEMO_PRODUCTS[:10])
        ]
        return demo, True


@st.cache_data(ttl=300, show_spinner=False)
def load_series(product_id: int, days: int = 90) -> tuple[dict[str, Any], bool]:
    try:
        return client.get_series(product_id, days=days), False
    except (APIError, ValueError, TypeError):
        product = next((p for p in DEMO_PRODUCTS if p["id"] == product_id), DEMO_PRODUCTS[0])
        points = []
        base = 35 + product_id * 4
        for index in range(days):
            value = base + 8 * math.sin(index / 7) + (index % 9) * 0.8
            if index == days - 1 and product_id % 3 == 1:
                value *= 2.1
            points.append({
                "date": (date.today() - timedelta(days=days - index - 1)).isoformat(),
                "value": round(max(0, value), 1),
            })
        return {"id": product_id, "name": product["name"], "series": points}, True


@st.cache_data(ttl=300, show_spinner=False)
def load_spike(product_id: int) -> tuple[dict[str, Any] | None, bool, str | None]:
    try:
        return client.get_spike(product_id), False, None
    except APIError as exc:
        if exc.status_code == 409:
            return None, False, "La API todavía no dispone de histórico suficiente para detectar un pico."
        return None, True, exc.message
    except (ValueError, TypeError) as exc:
        return None, True, str(exc)


def mock_demand(query: str, months: int, geo: str) -> dict[str, Any]:
    """Genera datos simulados respetando el contrato de respuesta de /v1/demand."""
    today = date.today()
    current_month = today.year * 12 + today.month - 1
    series = []
    for index in range(months):
        month_number = current_month - months + index + 1
        year, month_zero = divmod(month_number, 12)
        value = round(35 + 18 * math.sin(index / 2.8) + (index % 5) * 2, 1)
        series.append({
            "month": f"{year:04d}-{month_zero + 1:02d}",
            "value": max(0, value),
            "partial": index == months - 1,
        })

    complete_points = [point for point in series if not point["partial"]]
    recent_points = complete_points[-3:]
    previous_points = complete_points[-6:-3]
    recent = sum(point["value"] for point in recent_points) / len(recent_points)
    previous = (
        sum(point["value"] for point in previous_points) / len(previous_points)
        if previous_points else None
    )
    change = ((recent - previous) / previous * 100) if previous else None
    demand_index = (complete_points[-1] if complete_points else series[-1])["value"]

    return {
        "query": query,
        "source": "trends",
        "unit": "Índice relativo de Google Trends (0-100); no es el número de búsquedas.",
        "geo": geo,
        "note": "Datos simulados para probar la interfaz; no proceden de Google Trends.",
        "demand_index": demand_index,
        "level": "high" if demand_index >= 66 else "medium" if demand_index >= 33 else "low",
        "recent_avg": round(recent, 1),
        "previous_avg": round(previous, 1) if previous is not None else None,
        "change_pct": round(change, 1) if change is not None else None,
        "trend": "rising" if change is not None and change > 5 else "falling" if change is not None and change < -5 else "stable",
        "peak_month": max(complete_points or series, key=lambda point: point["value"])["month"],
        "months_analyzed": len(complete_points),
        "partial_month_ignored": True,
        "series": series,
    }


@st.cache_data(ttl=900, show_spinner=False)
def load_demand(query: str, months: int, geo: str) -> tuple[dict[str, Any] | None, str | None]:
    if USE_MOCK_DEMAND:
        return mock_demand(query, months, geo), None
    try:
        return client.get_demand(query, months=months, geo=geo), None
    except APIError as exc:
        return None, exc.message


def show_series_chart(points: list[dict[str, Any]]) -> None:
    if not points:
        st.info("No hay puntos disponibles para representar.")
        return
    st.line_chart(
        [{"fecha": point["date"], "interés": point["value"]} for point in points],
        x="fecha",
        y="interés",
    )


st.title("📈 TrendWatch")
st.caption("Observatorio de tendencias e interés de mercado")
st.write("Explora la demanda de términos, identifica productos en ascenso y vigila su evolución.")

products, products_are_demo = load_products()
rising, rising_are_demo = load_rising()

if products_are_demo or rising_are_demo:
    st.info("La API no está disponible en este momento. Las pantallas de productos utilizan datos de demostración.")

tab_demand, tab_rising, tab_watch = st.tabs(
    ["🔎 Búsqueda de demanda", "🚀 Productos en alza", "👁️ Producto vigilado"]
)

with tab_demand:
    st.subheader("Analiza el interés de un término")
    st.caption("Consulta la evolución mensual de un término por país.")
    with st.form("demand_form"):
        query = st.text_input("Término", placeholder="Ej. inteligencia artificial")
        col_months, col_geo = st.columns(2)
        with col_months:
            months = st.selectbox("Periodo", [6, 12, 24, 36], index=2)
        with col_geo:
            geo = st.selectbox("País", ["ES", "MX", "US", "AR", "CO"], index=0)
        submitted = st.form_submit_button("Buscar demanda", type="primary")

    if submitted:
        if len(query.strip()) < 2:
            st.warning("Escribe al menos dos caracteres.")
        else:
            with st.spinner("Consultando la demanda..."):
                demand, error = load_demand(query.strip(), months, geo)
            if error:
                st.error(f"No se pudo consultar /v1/demand: {error}")
                if not USE_MOCK_DEMAND:
                    st.caption("El modo simulado está desactivado. Se activará únicamente con USE_MOCK_DEMAND=true.")
            elif demand:
                if USE_MOCK_DEMAND:
                    st.warning("MODO DEMOSTRACIÓN: estos valores son simulados.")
                if demand.get("unit"):
                    st.caption(demand["unit"])
                if demand.get("note"):
                    st.caption(demand["note"])
                metric_cols = st.columns(4)
                metric_cols[0].metric("Índice actual", demand.get("demand_index", "—"))
                metric_cols[1].metric("Nivel", LEVELS.get(demand.get("level"), "—"))
                metric_cols[2].metric("Cambio", f'{demand.get("change_pct", 0):+.1f}%')
                metric_cols[3].metric("Tendencia", TRENDS.get(demand.get("trend"), "—"))
                series = demand.get("series", [])
                if series:
                    st.line_chart(
                        [{"mes": point["month"], "índice": point["value"]} for point in series],
                        x="mes",
                        y="índice",
                    )
                detail_cols = st.columns(3)
                detail_cols[0].metric("Media reciente", demand.get("recent_avg", "—"))
                detail_cols[1].metric("Media anterior", demand.get("previous_avg", "—"))
                detail_cols[2].metric("Mes de máximo", demand.get("peak_month", "—"))
                st.caption(
                    f"Fuente: {demand.get('source', '—')} · "
                    f"Periodo analizado: {demand.get('months_analyzed', len(series))} meses · "
                    f"Geografía: {demand.get('geo') or 'Global'}"
                )

with tab_rising:
    st.subheader("Productos con mayor crecimiento")
    st.caption("Ranking calculado por la API a partir de la evolución del interés.")
    if rising_are_demo:
        st.warning("Ranking de ejemplo: la API no está disponible.")
    if rising:
        st.dataframe(
            [
                {
                    "Producto": item.get("name"),
                    "Categoría": item.get("category"),
                    "Crecimiento (%)": round(item.get("growth", 0) * 100, 1),
                    "Pico detectado": "Sí" if item.get("is_spike") else "No",
                }
                for item in rising
            ],
            width="stretch",
            hide_index=True,
        )
        st.bar_chart(
            [{"producto": item.get("name"), "crecimiento (%)": item.get("growth", 0) * 100} for item in rising],
            x="producto",
            y="crecimiento (%)",
        )
    else:
        st.info("La API no ha devuelto productos en ascenso.")

with tab_watch:
    st.subheader("Vigila un producto")
    if not products:
        st.warning("No hay productos disponibles.")
    else:
        options = {f'{item["name"]} · {item.get("category", "sin categoría")}': item["id"] for item in products}
        selected_label = st.selectbox("Producto", list(options))
        selected_id = options[selected_label]
        days = st.select_slider("Histórico", options=[30, 60, 90, 180], value=90)
        series_data, series_are_demo = load_series(selected_id, days)
        if series_are_demo:
            st.warning("Histórico de ejemplo: no se pudo consultar la API.")
        st.write(f"**{series_data.get('name', selected_label)}**")
        show_series_chart(series_data.get("series", []))
        spike, spike_is_error, spike_message = load_spike(selected_id)
        if spike_is_error:
            st.error(f"No se pudo consultar la detección de picos: {spike_message}")
        elif spike is None:
            st.info(spike_message or "No hay resultado de detección de picos.")
        else:
            if spike.get("is_spike"):
                st.warning("Se ha detectado un posible pico de interés.")
            else:
                st.success("No se detecta un pico de interés actualmente.")
            spike_cols = st.columns(3)
            spike_growth = spike.get("growth")
            spike_cols[0].metric(
                "Crecimiento",
                f"{spike_growth * 100:+.1f}%" if isinstance(spike_growth, (int, float)) else "?",
            )
            spike_cols[1].metric("Último valor", spike.get("last_value", "—"))
            spike_cols[2].metric("Media de referencia", spike.get("baseline_mean", "—"))

st.divider()
st.caption("Índice de interés relativo, no ventas ni búsquedas exactas.")
st.caption(f"API configurada: {API_URL}")
