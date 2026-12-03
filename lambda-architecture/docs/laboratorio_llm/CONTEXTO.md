# Contexto del laboratorio Lambda

## Proyecto y entorno

| Dato | Valor observado |
|---|---|
| Repositorio y raíz Git | Repositorio `EldiegoGDL/Implementaci-n-de-Lambda`; raíz local `implementacion lambda`. |
| Proyecto | Subdirectorio `lambda-architecture`. |
| Rama | `agente`. |
| Commit evaluado | `d7d8690b7ea181b6b915340c552df8ac96d9323c` (`Validate preflight environment`). |
| Historial del preflight | `e2a5244` (`Add Docker daemon preflight`), `4d2daba` (`Check local service ports`), `d7d8690` (`Validate preflight environment`). Los tres commits modifican únicamente `lambda-architecture/preflight.py`. |
| Sistema operativo | Microsoft Windows 10 Pro, versión `10.0.19045`, compilación `19045`, 64 bits. |
| Shell | Windows PowerShell `5.1.19041.6456`. |
| Python | Python `3.12.1`; `sys.prefix != sys.base_prefix` devolvió `False` (no se detectó entorno virtual). |
| Docker | Docker CLI `29.2.1`, Docker Compose `v5.1.0`. El daemon no respondió a `docker ps`. |

## Estado actual

- **Implementación:** `lambda-architecture/preflight.py` comprueba Docker con `docker ps` y timeout de 10 segundos; revisa por separado los puertos TCP `localhost:9092`, `5432`, `5001`, `8000` y `3000` con timeout de 1 segundo; lee `.env` junto al script y valida variables requeridas y placeholders. No inicia scripts ni escribe en `.env`.
- **Configuración observada:** `.env` no existe junto a `preflight.py`. En la ejecución del preflight, Docker falló al conectar con `npipe:////./pipe/dockerDesktopLinuxEngine`, los cinco puertos dieron “sin respuesta” y la validación informó las ocho variables requeridas como faltantes.
- **Resultado del preflight:** `python .\preflight.py` terminó con código `1` en el entorno observado. No se probó con Docker activo ni con un `.env` real.
- **Comprobaciones de Python:** `python -m py_compile .\preflight.py` terminó con código `0`; `python -m compileall -q batch data_sources serving streaming main_launcher.py` terminó con código `0`. Ambos comprueban sintaxis, no ejecución end-to-end.
- **Validación de valores:** la función `validate_env_values(values)` pasó comprobaciones en memoria para variables faltantes y placeholders; no se probó la lectura de un archivo `.env` real o temporal.
- **Límite de configuración:** el preflight exige las ocho variables `KAFKA_BROKER`, `KAFKA_TOPIC_RAW`, `MLFLOW_URI`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD`. Los módulos de la aplicación tienen valores por defecto para siete: las primeras siete, excepto `DB_PASSWORD`. La diferencia de rigor queda pendiente de decisión.
- **Pruebas automatizadas:** no se encontraron archivos/carpetas de pruebas ni configuración o referencias de `pytest`/`unittest` en las búsquedas realizadas. No se ejecutó una suite automatizada.
- **Cambios de código pendientes:** ninguno observado; los tres commits del preflight están en el historial. No se hizo push.
- **Documentos locales:** `CONTEXTO.md` y `REPORTE_INDIVIDUAL.md` estaban sin seguimiento en la comprobación de estado previa a esta actualización.

## Comandos confirmados

Los comandos de Git se ejecutan desde la raíz del repositorio (`implementacion lambda`); los comandos de Python, desde el proyecto (`lambda-architecture`).

| Acción | Directorio | Comando | Resultado observado |
|---|---|---|---|
| Revisar estado Git | `implementacion lambda` | `git --no-pager status --short --branch` | Rama `agente`; antes de esta actualización, solo `CONTEXTO.md` y `REPORTE_INDIVIDUAL.md` aparecían sin seguimiento. |
| Identificar commit actual | `implementacion lambda` | `git --no-pager rev-parse HEAD` | `d7d8690b7ea181b6b915340c552df8ac96d9323c`. |
| Revisar commits del preflight | `implementacion lambda` | `git --no-pager show --stat --oneline e2a5244`; repetir para `4d2daba` y `d7d8690` | Cada resumen lista únicamente `lambda-architecture/preflight.py`. |
| Revisar versión de Python | `lambda-architecture` | `python --version` | `Python 3.12.1`. |
| Comprobar virtualenv | `lambda-architecture` | `python -c "import sys; print(sys.prefix != sys.base_prefix)"` | `False`. |
| Comprobar sintaxis del preflight | `lambda-architecture` | `python -m py_compile .\preflight.py` | Código de salida `0`. |
| Comprobar sintaxis del proyecto | `lambda-architecture` | `python -m compileall -q batch data_sources serving streaming main_launcher.py` | Código de salida `0`. |
| Ejecutar preflight | `lambda-architecture` | `python .\preflight.py` | Docker no responde; cinco puertos sin respuesta; `.env` ausente y ocho variables faltantes; código de salida `1`. |
| Comprobar `.env` junto al script | `lambda-architecture` | `Test-Path .\.env` | `False`. |

## Pendientes y límites

- El comportamiento con Docker/servicios activos y el flujo end-to-end: **NO PROBADO**.
- La lectura real de un archivo `.env`: **NO PROBADO**; el archivo no existe. No se creó ni modificó `.env`.
- Compatibilidad fuera de Windows 10 Pro y del entorno de Python indicado: **NO PROBADO**.
- Acordar si la validación estricta de las ocho variables debe mantenerse aunque siete variables tengan defaults en los módulos existentes.
- El repositorio no tiene pruebas automatizadas encontradas en la inspección descrita; solo se hicieron comprobaciones manuales y de sintaxis.

## Continuación

**Siguiente tarea:** entregar el `REPORTE_INDIVIDUAL.md`; antes de documentarlo en un commit, revisar y retirar cualquier referencia que pueda exponer valores de credenciales.  
**Resultado esperado:** reporte revisado sin secretos, con límites y resultados no probados claramente identificados.  
**Última actualización:** 2026-12-03, Diego Ignacio Garcia Diaz de Leon.
