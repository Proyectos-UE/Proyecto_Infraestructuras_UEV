"""Cliente HTTP para los endpoints públicos de TrendWatch.

No contiene lógica de interfaz y no realiza operaciones de escritura.
"""
from __future__ import annotations

import os
from typing import Any
from urllib.parse import quote

import requests


DEFAULT_API_URL = "http://localhost:8000"
DEFAULT_TIMEOUT = 10


class APIError(Exception):
    """Error controlado devuelto por la API o por la conexión HTTP."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class TrendWatchClient:
    """Cliente de solo lectura para la API pública de TrendWatch."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        self.base_url = (base_url or os.getenv("API_URL", DEFAULT_API_URL)).rstrip("/")
        self.timeout = timeout

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Ejecuta un GET y normaliza errores de red, HTTP y JSON."""
        url = f"{self.base_url}{path}"
        try:
            response = requests.get(url, params=params, timeout=self.timeout)
        except requests.Timeout as exc:
            raise APIError("La API ha tardado demasiado en responder.") from exc
        except requests.ConnectionError as exc:
            raise APIError("No se pudo conectar con la API. Comprueba que esté activa.") from exc
        except requests.RequestException as exc:
            raise APIError(f"Error de comunicación con la API: {exc}") from exc

        if not response.ok:
            message = self._error_message(response)
            raise APIError(message, status_code=response.status_code)

        try:
            return response.json()
        except ValueError as exc:
            raise APIError("La API devolvió una respuesta que no es JSON.") from exc

    @staticmethod
    def _error_message(response: requests.Response) -> str:
        """Lee detail como texto o como lista (errores de validación 422)."""
        try:
            payload = response.json()
        except ValueError:
            payload = {}

        detail = payload.get("detail") if isinstance(payload, dict) else None
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list):
            messages = []
            for item in detail:
                if isinstance(item, dict):
                    location = " → ".join(str(part) for part in item.get("loc", []))
                    message = item.get("msg", "Error de validación")
                    messages.append(f"{location}: {message}" if location else str(message))
                else:
                    messages.append(str(item))
            return "; ".join(messages) or "Error de validación."
        return response.text or f"Error HTTP {response.status_code}"

    def get_products(self, limit: int = 100, offset: int = 0) -> dict[str, Any]:
        """Obtiene la página de productos vigilados."""
        return self._get("/v1/products", {"limit": limit, "offset": offset})

    def get_rising(self, limit: int = 10) -> list[dict[str, Any]]:
        """Obtiene productos ordenados por crecimiento."""
        return self._get("/v1/rankings/rising", {"limit": limit})

    def get_series(self, product_id: int, days: int = 90) -> dict[str, Any]:
        """Obtiene la serie diaria de un producto."""
        return self._get(f"/v1/products/{product_id}/series", {"days": days})

    def get_spike(self, product_id: int) -> dict[str, Any]:
        """Consulta si un producto presenta un pico."""
        return self._get(f"/v1/products/{product_id}/spike")

    def search(
        self,
        query: str,
        months: int = 24,
        geo: str = "ES",
        source: str = "auto",
    ) -> dict[str, Any]:
        """Busca interés mensual; el índice no representa ventas ni búsquedas exactas."""
        return self._get(
            "/v1/search",
            {"q": query, "months": months, "geo": geo, "source": source},
        )

    def get_demand(
        self,
        query: str,
        months: int = 24,
        geo: str = "ES",
    ) -> dict[str, Any]:
        """Consulta el endpoint de demanda previsto para la integración."""
        return self._get(
            "/v1/demand",
            {"q": query, "months": months, "geo": geo},
        )
