# Declaración individual de autoría y uso de inteligencia artificial

**Proyecto:** TrendWatch\
**Autor:** Alessandro Matos\
**Cuenta de GitHub:** `alessandromatos06-sys`\
**Ámbito:** Dashboard Streamlit y calidad de la interfaz\
**Fecha:** 10 de diciembre de 2026

## 1. Mi aportación al proyecto

Mi responsabilidad principal dentro de TrendWatch fue desarrollar el
dashboard, es decir, la parte visual desde la que se pueden consultar y
explorar los datos ofrecidos por la API.

### Documentación inicial

En el commit `149119d8` incorporé el README inicial del proyecto, con su
descripción, objetivo y presentación general.

### Desarrollo del dashboard

En el commit `eaa61050` incorporé la primera versión del dashboard y sus
archivos asociados:

-   `dashboard/app.py`: aplicación e interfaz principal desarrollada con
    Streamlit.
-   `dashboard/client.py`: cliente HTTP para comunicarse con la API y
    gestionar las respuestas y errores.
-   `dashboard/test_client.py`: pruebas del cliente.
-   `dashboard/Dockerfile`: imagen específica para ejecutar el
    dashboard.
-   `dashboard/docker-compose.snippet.yml`: fragmento de configuración
    para integrarlo con Docker Compose.
-   `dashboard/requirements.txt`: dependencias necesarias.
-   `dashboard/README.md`: documentación de uso del dashboard.
-   Actualización del README principal para explicar la incorporación
    del dashboard.

La interfaz permite consultar la demanda de un término, visualizar
productos con crecimiento y revisar la evolución de un producto. El
dashboard funciona como cliente de la API: consulta sus endpoints
públicos y presenta los resultados, sin modificar los datos del
servicio.

## 2. Uso de inteligencia artificial

Durante el desarrollo utilicé ChatGPT como herramienta de apoyo para
analizar errores, revisar el comportamiento de la interfaz y preparar
correcciones. No presento todo el trabajo como generado por IA: la
herramienta intervino como apoyo en una fase concreta de mejora y
depuración.

La asistencia de ChatGPT se centró en los siguientes aspectos:

-   Corregir la escala de los porcentajes de los datos simulados para
    que se mostraran correctamente.
-   Evitar que los valores nulos de variación aparecieran como si fueran
    un porcentaje real.
-   Mantener el resultado de una búsqueda al interactuar con otros
    controles de Streamlit mediante `session_state`.
-   Mostrar de forma más clara la fuente de los datos y la fecha del
    último dato disponible.
-   Mejorar la coherencia de la demanda simulada y distinguirla de los
    datos reales.
-   Preparar pruebas de regresión para comprobar los comportamientos
    anteriores.

El historial refleja esta fase en dos commits:

-   `8fc963d0`: incorporé un script temporal de corrección.
-   `5aa601ed`: registré los cambios en `dashboard/app.py`, retiré el
    script temporal y añadí `dashboard/test_dashboard_quality.py`.

Las pruebas añadidas comprueban la identificación de datos de
demostración, el tratamiento de valores nulos, la persistencia del
resultado de búsqueda y el etiquetado de la demanda simulada.

Por tanto, declaro expresamente que utilicé ChatGPT para apoyar el
análisis y la preparación de estas correcciones. Los cambios integrados
y las pruebas aparecen registrados en mis commits.

## 3. Qué hice directamente y qué hice con ayuda de IA

**Trabajo de desarrollo registrado a mi nombre:**

-   Preparación de la documentación inicial.
-   Creación e incorporación de la estructura del dashboard.
-   Desarrollo de la interfaz Streamlit y del cliente HTTP.
-   Incorporación de las pruebas iniciales del cliente.
-   Preparación de los archivos de configuración y documentación propios
    del dashboard.
-   Integración de la primera versión del dashboard en el proyecto.

**Trabajo realizado con asistencia de IA:**

-   Análisis de problemas detectados en la interfaz y en los datos
    simulados.
-   Propuesta y preparación de correcciones para porcentajes, valores
    nulos y persistencia de búsquedas.
-   Mejora de la identificación de fuentes y de los datos de
    demostración.
-   Apoyo en la preparación de pruebas de regresión para verificar esos
    comportamientos.

Esta separación describe el uso que hice de la herramienta. No implica
que ChatGPT sea autor único de los cambios ni que el historial de Git
permita identificar quién escribió cada línea individual.

## 4. Alcance y límites de la declaración

La atribución de los cambios se basa en los commits y archivos del
repositorio que aparecen asociados a mi cuenta. El historial permite
identificar qué cambios registré, pero no demuestra por sí solo la
autoría material de cada línea ni recoge necesariamente todas las tareas
realizadas fuera de GitHub.

Tampoco afirmo que se haya integrado Gemini u otro modelo generativo
dentro de la aplicación. La IA declarada aquí se utilizó como
herramienta externa de apoyo durante el desarrollo.

## 5. Declaración final

Mi aportación individual a TrendWatch se centró en el desarrollo del
dashboard con Streamlit, su comunicación con la API, la documentación y
las pruebas iniciales. Posteriormente utilicé ChatGPT como apoyo para
analizar y corregir determinados problemas de la interfaz y de los datos
simulados, así como para preparar pruebas de regresión.

Declaro este uso de inteligencia artificial de forma transparente. La
herramienta me ayudó en tareas concretas de análisis y corrección,
mientras que asumo la responsabilidad sobre el trabajo que incorporé y
presento como parte de mi contribución al proyecto.

------------------------------------------------------------------------

## Referencias de trazabilidad

-   `149119d8` --- documentación inicial.
-   `eaa61050` --- incorporación del dashboard principal.
-   `8fc963d0` --- incorporación del script temporal de corrección.
-   `5aa601ed` --- aplicación de correcciones, retirada del script
    temporal e incorporación de pruebas de calidad.
-   PR #13 --- integración del dashboard.
-   PR #17 y PR #18 --- fase posterior de correcciones del dashboard.
