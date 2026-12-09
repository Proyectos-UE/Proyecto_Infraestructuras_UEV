"""Resumen de demanda estimada a partir de una serie mensual de interés.

El resultado es un índice de interés relativo es decir, no son ventas ni número de búsquedas.
"""
from __future__ import annotations

from statistics import mean

LOW_THRESHOLD = 34       # demand_index por debajo -> "low"
HIGH_THRESHOLD = 67      # demand_index desde este valor -> "high"
TREND_THRESHOLD = 10     # % de cambio para considerar que sube o baja
WINDOW_MONTHS = 3        # meses de cada tramo que se compara (reciente y anterior)
MIN_COMPLETE_MONTHS = 6  # histórico mínimo de meses completos


def estimate_demand(months: list[dict]) -> dict | None:
    """Resume la demanda de una serie [{"month", "value", "partial"}]. None si falta histórico."""
    complete = [m for m in months if not m["partial"]]  # el mes en curso está incompleto
    if len(complete) < MIN_COMPLETE_MONTHS:
        return None

    values = [m["value"] for m in complete]
    recent = mean(values[-WINDOW_MONTHS:])
    previous = mean(values[-2 * WINDOW_MONTHS:-WINDOW_MONTHS])
    top = max(values)

    index = round(recent / top * 100, 1) if top else 0.0
    if index < LOW_THRESHOLD:
        level = "low"
    elif index < HIGH_THRESHOLD:
        level = "medium"
    else:
        level = "high"

    if previous == 0:
        change = None
        trend = "rising" if recent > 0 else "stable"
    else:
        change = round((recent - previous) / previous * 100, 1)
        if change >= TREND_THRESHOLD:
            trend = "rising"
        elif change <= -TREND_THRESHOLD:
            trend = "falling"
        else:
            trend = "stable"

    return {
        "demand_index": index,
        "level": level,
        "recent_avg": round(recent, 1),
        "previous_avg": round(previous, 1),
        "change_pct": change,
        "trend": trend,
        # al recorrer del más reciente al más antiguo, en un empate gana el más reciente
        "peak_month": max(reversed(complete), key=lambda m: m["value"])["month"],
        "months_analyzed": len(complete),
    }
