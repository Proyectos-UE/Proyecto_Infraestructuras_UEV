# Dashboard TrendWatch

Interfaz web con Streamlit que consume endpoints p?blicos de TrendWatch mediante peticiones HTTP de solo lectura.

## Requisitos

- Python 3.10 o superior.
- La API TrendWatch arrancada en `http://localhost:8000` para consultar productos, rankings y series.
- Dependencias instaladas desde `dashboard/requirements.txt`.

## Ejecuci?n local

Desde la ra?z del repositorio:

```powershell
python -m pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

La aplicaci?n estar? disponible normalmente en `http://localhost:8501`.

## Configuraci?n

| Variable | Por defecto | Descripci?n |
|---|---|---|
| `API_URL` | `http://localhost:8000` | URL base de la API. En Docker Compose se configura como `http://api:8000`. |
| `USE_MOCK_DEMAND` | `false` | Si se establece en `true`, la pantalla de b?squeda de demanda utiliza datos simulados para probar la interfaz. |

El modo simulado est? desactivado por defecto. Sus resultados no proceden de Google Trends y se identifican en pantalla como demostraci?n. La API de esta rama todav?a no incluye `/v1/demand`; la pantalla de b?squeda funcionar? con datos reales cuando ese endpoint se integre.

## Pantallas

1. **B?squeda de demanda:** consulta `/v1/demand` y muestra el ?ndice de inter?s estimado, nivel, tendencia, evoluci?n mensual y mes de m?ximo inter?s. Puede probarse con `USE_MOCK_DEMAND=true` mientras se integra el endpoint.
2. **Productos en alza:** consulta `/v1/rankings/rising` y muestra el crecimiento porcentual y los posibles picos. Si la API no responde, presenta datos de ejemplo identificados como tales.
3. **Producto vigilado:** permite seleccionar un producto, consultar su serie diaria y revisar la detecci?n de picos. Si la API no responde, utiliza datos de ejemplo; el hist?rico insuficiente se comunica sin mostrar un traceback.

El dashboard solo realiza peticiones `GET` a endpoints p?blicos. No necesita claves de API y todas las peticiones HTTP tienen timeout.

> ?ndice de inter?s relativo, no ventas ni b?squedas exactas.
