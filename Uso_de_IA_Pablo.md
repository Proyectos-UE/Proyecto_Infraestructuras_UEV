# Declaración de Autoría y Uso de Inteligencia Artificial — Proyecto TrendWatch

**Alumno:** Pablo Díaz García  
**Cuenta de GitHub:** `Pablo Diaz Garcial`  
**Rama de referencia:** `feat/Entrega_Final` (commit `21a3bfe1`)  
**Fecha:** 10/12/2026  

---

## 1. Propósito del documento

Este documento recoge de forma transparente la atribución de autoría y el grado de asistencia mediante herramientas de Inteligencia Artificial (IA) generativa en las distintas fases del desarrollo del proyecto **TrendWatch**, específicamente en las áreas de arquitectura del proyecto, implementación base, contenerización con Docker, ajustes de interfaz, gestión del repositorio y diseño teórico de despliegue.

El objetivo de esta declaración es diferenciar con claridad las aportaciones realizadas íntegramente de forma manual, aquellas desarrolladas mediante un flujo iterativo de colaboración humano-IA y los bloques generados exclusivamente con asistencia de IA.

---

## 2. Resumen cuantitativo de distribución de autoría

Del total de **6 bloques principales** de trabajo auditados en el historial de GitHub y la documentación de defensa del proyecto:

* **Autoría 100% Manual (Yo):** 2 de 6 bloques ($33.3\%$) — *Ajustes de interfaz en Streamlit y gestión de integración/ramas.*
* **Colaboración (Yo + IA):** 3 de 6 bloques ($50.0\%$) — *Estructura inicial, base funcional de la segunda entrega e infraestructura Docker.*
* **Autoría 100% IA:** 1 de 6 bloques ($16.7\%$) — *Propuesta teórica de arquitectura en AWS.*

---

## 3. Desglose detallado por actividad y trazabilidad en Git

| Actividad / Módulo | Trazabilidad Git (`Commits` / `PRs`) | Nivel de Autoría | Descripción del proceso y alcance de la IA |
| :--- | :--- | :--- | :--- |
| **1. Estructura inicial del proyecto** | Commit `951cd041` | **Colaboración (Yo + IA)** | Definición inicial del esqueleto de carpetas, servicios, conectores, modelos, detección, pruebas, documentación, Docker y CI. La IA asistió en la generación de plantillas estructurales base, mientras que la organización y adaptación al alcance del proyecto fueron dirigidas manualmente. *(Nota: Esta organización inicial fue posteriormente refactorizada en la versión final).* |
| **2. Base de la segunda entrega** | Commit `8a0aaa3e` | **Colaboración (Yo + IA)** | Incorporación de los módulos principales (`main.py`, `ingest.py`, `search.py`, `spike.py`), datos semilla (`data/products.json`), configuración de tests (`conftest.py`), pruebas unitarias y dependencias. Se utilizó IA para acelerar el *boilerplate* de endpoints, lógica de apoyo y casos de prueba, con revisión, integración y validación manual del funcionamiento conjunto. |
| **3. Configuración y despliegue Docker** | Commits `c53c1a04`, `ec6964d6`, `ec923d85`, `7b1e0387`, `c7d46077`<br>Ramas `feat/Docker`, `feat/Docker-Soluciones`<br>PR `#14` | **Colaboración (Yo + IA)** | Creación y depuración de `Dockerfile`, `docker-compose.yml` y `.dockerignore`, además del ajuste de `.env.example` y `.gitignore`. La IA proporcionó borradores iniciales de configuración; la resolución de problemas de red interna (`http://api:8000`), persistencia mediante el volumen `trendwatch-data`, configuración del `healthcheck` sobre `/health` y pruebas de arranque real fueron ejecutadas y depuradas manualmente. |
| **4. Ajustes del dashboard (Streamlit)** | Commit `7bc5d900`<br>Rama `feat/Dashboard-Soluciones`<br>PR `#15` | **100% Yo** | Trabajo realizado íntegramente de forma manual: traducción al español de etiquetas de nivel y tendencia, corrección de textos de interfaz, ajuste de ancho de tablas y fijación de la versión mínima de `Streamlit >= 1.50` en las dependencias. |
| **5. Gestión de ramas y revisión de PRs** | PRs `#12`, `#13`, `#16`<br>Rama `feat/Entrega_Final` | **100% Yo** | Coordinación integral del flujo de trabajo en GitHub sin intervención de IA: revisión e integración de *Pull Requests* de compañeros, resolución manual de conflictos de fusión y mantenimiento de la integridad de las ramas de entrega. |
| **6. Propuesta teórica de despliegue en AWS** | Documentación de arquitectura / Defensa oral | **100% IA** | Diseño conceptual solicitado íntegramente a herramientas de IA para plantear una posible arquitectura futura en la nube (instancias EC2 con volúmenes EBS, *Security Groups*, proxy inverso con HTTPS, roles IAM y gestión externa de secretos). No corresponde a un despliegue real ejecutado ni a código en producción. |

---

## 4. Metodología de validación y control de calidad

En todos los bloques donde intervino la Inteligencia Artificial (**Actividades 1, 2 y 3**), se aplicó un criterio estricto de supervisión humana antes de integrar los cambios en el repositorio:

1. **Comprensión y revisión línea por línea:** Ningún bloque de código o configuración fue subido sin verificar su propósito, dependencias y compatibilidad con el resto del sistema.
2. **Pruebas de integración local:** Toda la configuración de contenedores (`docker compose up --build`) y comunicación entre la API FastAPI y el dashboard Streamlit fue ejecutada y verificada en entorno local para garantizar su reproducibilidad.
3. **Transparencia en la defensa:** Se distingue explícitamente entre la infraestructura operativa y verificable en el repositorio (Docker, API, tests y dashboard) y el planteamiento teórico de despliegue en AWS generado por IA.

---

## 5. Declaración final de responsabilidad

Como autor de las aportaciones registradas bajo mi usuario en el repositorio de **TrendWatch**, declaro que la información contenida en este informe refleja fielmente el uso real de herramientas de Inteligencia Artificial durante el desarrollo del trabajo, asumiendo la plena responsabilidad técnica sobre el código, la arquitectura de contenedores y las integraciones presentadas.