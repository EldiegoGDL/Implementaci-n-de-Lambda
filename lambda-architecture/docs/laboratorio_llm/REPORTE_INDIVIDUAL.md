# Reporte individual de mejora arquitectónica con apoyo de un LLM

> **Estado del borrador:** las secciones 1 a 5 y 8 se llenaron solo con evidencia registrada durante el trabajo. Los datos que no se capturaron figuran como `PENDIENTE` o `NO PROBADO`. Las secciones 6 y 7 contienen hechos de apoyo y preguntas guía; las respuestas deben escribirse con tus propias palabras. Revisa cada afirmación contra el repositorio antes de entregar.

## 1. Datos de identificación y versión evaluada

| Dato | Información |
|---|---|
| Nombre de quien entrega | Diego Ignacio Garcia Diaz de Leon |
| Grupo y equipo, si aplica | Equipo Zero Downtime;  |
| Repositorio o copia evaluada | https://github.com/EldiegoGDL/Implementaci-n-de-Lambda (copia local; raíz Git `implementacion lambda`, proyecto en el subdirectorio `lambda-architecture`) |
| Rama | `agente` |
| Commit inicial | `08bb8100315bd99315f0f66ce3b24c83d67a2de5` ("incorporacion del agente reintento 2"); fecha: 2026-11-21 13:11:02 -0600 |
| Commit final | `d7d8690` ("Validate preflight environment"); SHA completo `d7d8690b7ea181b6b915340c552df8ac96d9323c`; fecha: 2026-12-03 14:52:56 -0600 |
| Fecha de elaboración | 2026-12-03 |
| Agente/modelo y forma de acceso | Copilot SDK dentro de VS Code, con terminal PowerShell local; versión del modelo: PENDIENTE (no se capturó) |
| Sistema operativo usado | Microsoft Windows 10 Pro, versión 10.0.19045, 64 bits |

## 2. Resumen ejecutivo

- **Necesidad o problema observado:** el entorno local no permite saber, antes de arrancar los scripts, si Docker está activo, si los puertos de los servicios responden y si la configuración `.env` existe y es válida. En el estado inicial el daemon de Docker no respondía, los cinco puertos esperados estaban cerrados y no existía `.env`.
- **Mejora propuesta e implementada:** un script de diagnóstico independiente, `lambda-architecture/preflight.py`, que revisa el daemon Docker (`docker ps`), cinco puertos locales y la validez de `.env`, sin iniciar servicios ni modificar datos. Se implementó en tres commits (`e2a5244`, `4d2daba`, `d7d8690`).
- **Resultado comprobado:** con el stack detenido y sin `.env`, el script informa el error de Docker, los cinco puertos como "sin respuesta" y las ocho variables como faltantes, y termina con código 1. Los resultados de los puertos coinciden con `Test-NetConnection`. La validación de placeholders se comprobó con valores en memoria.
- **Limitación más importante:** todas las pruebas se hicieron con Docker detenido. El caso con el stack activo (puertos abiertos, `.env` válido, código de salida 0) es `NO PROBADO`.

## 3. Estado inicial y alcance

### 3.1 Estado del proyecto antes de intervenir

- **Commit y rama de partida:** rama `agente`, commit `08bb810…`. Entre ese commit y el HEAD previo al preflight (`e02bf57`) hay tres commits (`01b11d8`, `c796a7b`, `e02bf57`) cuyo diff neto solo añade 174 líneas a `AVANCE_SABADO.md`; no modifican el código del sistema.
- **Cambios locales previos que se conservaron:** al redactar el avance, `git status --short --branch` no mostró archivos modificados ni sin seguimiento. Durante el trabajo, `lambda-architecture/docs/laboratorio_llm/CONTEXTO.md` (y después este reporte) aparecen sin seguimiento y se preservaron sin incluirlos en los commits del preflight.
- **Entorno donde se inspeccionó y ejecutó:** Windows 10 Pro 10.0.19045, Python 3.12.1, Docker CLI 29.2.1, Docker Compose v5.1.0. Docker Desktop: daemon no disponible. Python no está en un entorno virtual (`sys.prefix != sys.base_prefix` dio `False`); PowerShell 5.1.19041.6456.
- **Comportamiento inicial que se observó:** `docker ps` falló al conectar con `npipe:////./pipe/dockerDesktopLinuxEngine`; `Test-NetConnection` a `9092`, `5432`, `5001`, `8000` y `3000` devolvió `False` en los cinco; no existe `.env`; `.env.example` propone `tu_usuario_aqui` y `tu_password_aqui`, que no coinciden con `admin/admin` de Compose. `python -m compileall` sobre los módulos existentes terminó sin errores (solo valida sintaxis).

### 3.2 Alcance de la mejora

- **Problema y evidencia:** arranque sin comprobaciones previas; evidencia en 3.1 (error de Docker, puertos cerrados, `.env` ausente con placeholders en el ejemplo).
- **Persona, proceso o calidad beneficiada:** quien ejecuta o depura el laboratorio. Reduce la adivinación y el arranque parcial de scripts sin sus dependencias.
- **Qué sí incluye:** una comprobación previa no destructiva en un archivo nuevo, `lambda-architecture/preflight.py`.
- **Qué queda fuera:** tablas, payloads Kafka, topic `ecg_raw`, modelo `model_ecg`, rutas HTTP, `docker-compose.yml`, `main_launcher.py`, autenticación, despliegue remoto y migraciones. Tampoco inicia contenedores ni scripts.
- **Criterios de aceptación definidos antes de implementar:**
  1. Con Docker detenido, el preflight informa que el daemon no está disponible y muestra el comando fallido, sin excepción no controlada.
  2. Con el stack detenido, informa por separado cada uno de los puertos `9092`, `5432`, `5001`, `8000` y `3000`.
  3. Señala `.env` ausente, variables críticas faltantes y valores placeholder como inválidos, sin mostrar valores.
  4. Con el stack activo, solo pasa cada check cuyo puerto esté abierto, sin afirmar éxito end-to-end.
  5. Los contratos existentes (topic, modelo, tablas, rutas, nombres de variables) permanecen sin cambios.

### 3.3 Decisión de diseño

| Alternativa considerada | Ventaja | Costo o riesgo | Decisión |
|---|---|---|---|
| Script auxiliar independiente (`preflight.py`) | Se prueba por separado; no toca código existente | No queda integrado en la interfaz del lanzador | Elegida |
| Integrar el preflight en `main_launcher.py` | El usuario lo ve al arrancar | Modifica un componente existente y es más difícil de probar de forma aislada | Descartada para esta iteración |

**Decisión final del estudiante/equipo:** crear solo `lambda-architecture/preflight.py`, en tres pasos con un commit cada uno. Confirmación formal del equipo: PENDIENTE.  
**Contratos o límites que se debían preservar:** broker `localhost:9092` y topic `ecg_raw`; tablas `cardiac_anomalies` y `vitals_daily_batch`; rutas HTTP `/`, `/realtime`, `/batch`, `/summary` y `/unified/{patient_id}`; modelo `model_ecg` y URI MLflow `http://localhost:5001`; variables `KAFKA_BROKER`, `KAFKA_TOPIC_RAW`, `MLFLOW_URI`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.

## 4. Arquitectura antes y después

Las tres vistas describen la versión del commit final `d7d8690`. La arquitectura Lambda existente (sensor, Kafka, Data Lake, detector, batch, API, MLflow, PostgreSQL, GUI) no cambió; las vistas completas del estado inicial están en `AVANCE_SABADO.md`. Aquí se muestra el elemento añadido y su relación con lo existente.

### 4.1 Vista estática: componentes y dependencias

```mermaid
flowchart LR
  PRE["lambda-architecture/preflight.py<br/>check_docker_daemon, check_ports,<br/>read_env_values, validate_env_values"]
  DK["docker CLI<br/>comando: docker ps"]
  ENV[(".env junto al script<br/>solo lectura; no existe")]
  subgraph SERV["Servicios declarados en Compose o del proyecto (solo consulta TCP)"]
    KAF["Kafka :9092"]
    PG["PostgreSQL :5432"]
    MLF["MLflow :5001"]
    API["FastAPI :8000"]
    GRAF["Grafana :3000"]
  end
  LAUNCH["main_launcher.py<br/>sin cambios; sin relación con preflight"]
  PRE -->|"subprocess.run, timeout 10 s"| DK
  PRE -->|"socket.create_connection, timeout 1 s"| SERV
  PRE -->|"lectura de variables"| ENV
```

| Elemento del diagrama | Responsabilidad observada | Archivo, función o configuración | Cambio realizado |
|---|---|---|---|
| `preflight.py` | Diagnóstico previo al arranque: Docker, puertos y `.env` | `lambda-architecture/preflight.py` (`check_docker_daemon`, `check_ports`, `read_env_values`, `validate_env_values`, `main`) | Sí: archivo nuevo |
| docker CLI | Consulta del estado del daemon | Invocado con `subprocess.run(["docker", "ps"], timeout=10)` | No |
| `.env` | Configuración de variables críticas | Se busca junto a `preflight.py`; no existe en el árbol | No (no se crea ni modifica) |
| Servicios (Kafka, PostgreSQL, MLflow, FastAPI, Grafana) | Servicios existentes del sistema | Puertos fijados en `PORTS` dentro de `preflight.py` | No |
| `main_launcher.py` | Lanzador y supervisor de scripts | `lambda-architecture/main_launcher.py` | No |

**Descripción y evidencia:** `preflight.py` no es importado por ningún otro módulo ni importa módulos del proyecto; usa solo la biblioteca estándar (`subprocess`, `socket`, `pathlib`, `sys`). La ausencia de relaciones con los módulos existentes se apoya en que los tres commits solo modifican `preflight.py` (`git show --stat --oneline` de cada uno).

### 4.2 Vista física: despliegue y entorno de ejecución

```mermaid
flowchart TB
  subgraph HOST["Windows 10 Pro 10.0.19045, 64 bits: host local"]
    PY["Python 3.12.1<br/>python preflight.py"]
    CLI["Docker CLI 29.2.1<br/>Compose v5.1.0"]
  end
  subgraph DD["Docker Desktop: daemon NO disponible en las pruebas"]
    SV["Servicios declarados en Compose<br/>Kafka 9092, PostgreSQL 5432, MLflow 5001, Grafana 3000"]
  end
  PY -->|"subprocess"| CLI
  CLI -->|"npipe dockerDesktopLinuxEngine: falla"| DD
  PY -.->|"TCP localhost: sin respuesta"| SV
```

| Nodo o entorno | Elementos que ejecuta/aloja | Tecnología y versión confirmadas | Evidencia o estado |
|---|---|---|---|
| Host Windows | `preflight.py` y el Docker CLI | Windows 10 Pro 10.0.19045; Python 3.12.1; Docker CLI 29.2.1; Compose v5.1.0 | Salidas de ejecución (apéndice) |
| Docker Desktop | Servicios declarados en `docker-compose.yml` | Daemon no disponible | Error de `docker ps` (apéndice) |

**Descripción, diferencias entre entornos y evidencia:** `preflight.py` corre en el host Windows; consulta al daemon mediante el CLI y a los servicios mediante TCP a `localhost`. FastAPI (`:8000`) corre como script local, no como contenedor. Cómo se comporta el preflight con Docker activo en este mismo host: `NO PROBADO`. Si WSL o una VM participan: PENDIENTE.

### 4.3 Vista dinámica: escenario en tiempo de ejecución

**Escenario elegido:** ejecución de `python .\preflight.py` desde `lambda-architecture` con el stack detenido y sin `.env`.  
**Resultado esperado:** error de Docker con el comando, cinco puertos "sin respuesta", `.env` ausente con ocho variables faltantes, código de salida 1.  
**Resultado observado:** coincide con lo esperado (ver apéndice).

```mermaid
sequenceDiagram
  participant U as Estudiante (PowerShell)
  participant P as preflight.py
  participant D as docker CLI
  participant S as Puertos localhost
  participant E as .env
  U->>P: python preflight.py
  P->>D: docker ps (timeout 10 s)
  D-->>P: error: no conecta con dockerDesktopLinuxEngine, codigo 1
  P->>S: conexion TCP a 9092, 5432, 5001, 8000, 3000 (timeout 1 s c/u)
  S-->>P: sin respuesta (los cinco)
  P->>E: leer .env junto al script
  E-->>P: FileNotFoundError
  P-->>U: ocho variables faltantes; codigo de salida 1
```

**Descripción y evidencia por paso:** cada mensaje corresponde a una función de `preflight.py` (`check_docker_daemon`, `check_ports`, `read_env_values`, `validate_env_values`). El flujo no inicia procesos del proyecto ni escribe datos. El flujo normal sensor → Kafka → Data Lake/Speed → PostgreSQL → API no participa y no se ejecutó.

### 4.4 Correspondencia y efecto de la mejora

| Elemento o relación modificada | Vista estática | Vista física | Vista dinámica | Evidencia en código/prueba |
|---|---|---|---|---|
| `preflight.py` (nuevo) | Componente de diagnóstico independiente | Se ejecuta en el host Windows; no añade nodos | Escenario de preflight antes de arrancar | Commits `e2a5244`, `4d2daba`, `d7d8690` |
| Resto del sistema | No cambia | No cambia (sin imágenes, volúmenes, puertos ni contenedores nuevos) | El flujo normal permanece igual | `git show --stat` de los tres commits: solo `preflight.py` |

**Coherencia entre las vistas:** el mismo componente, `preflight.py`, aparece en las tres vistas: como módulo (estática), como proceso en el host (física) y como participante del escenario (dinámica). Los puertos son los mismos en las tres.  
**Pendientes o inferencias:** comportamiento con el stack activo (`NO PROBADO`). Los scripts del proyecto llaman `load_dotenv()` sin ruta explícita y leen las variables con `os.getenv`; siete de las ocho variables tienen valor por defecto en el código (ver 5.1). Dónde busca exactamente `load_dotenv()` el archivo `.env`: PENDIENTE de verificar; el preflight solo mira `lambda-architecture/.env`.

## 5. Implementación y cuidado de la arquitectura

### 5.1 Cambios realizados

| Archivo | Cambio realizado | Razón | Efecto arquitectónico esperado |
|---|---|---|---|
| `lambda-architecture/preflight.py` (commit `e2a5244`) | Archivo nuevo (58 líneas): `check_docker_daemon` ejecuta `docker ps` con timeout de 10 s y maneja `FileNotFoundError`, `TimeoutExpired` y `OSError` | Criterio 1 | Ninguno sobre componentes existentes |
| `lambda-architecture/preflight.py` (commit `4d2daba`) | `check_ports`: comprueba por separado cinco puertos en `localhost` con timeout de 1 s; "abierto" indica solo conexión TCP | Criterio 2 | Ninguno |
| `lambda-architecture/preflight.py` (commit `d7d8690`) | `validate_env_values` y `read_env_values`: lectura de `.env` junto al script, detección de variables faltantes y placeholders, sin imprimir valores; `main` devuelve 0 solo si todo pasa | Criterio 3 | Ninguno |

- **Responsabilidad que se mantuvo o se reasignó:** se mantuvieron todas; se añadió una responsabilidad nueva (diagnóstico previo) en un archivo aparte.
- **Interfaces/formato/configuración que se conservaron:** topic, modelo, tablas, rutas, URI y nombres de variables. Evidencia: los tres commits solo contienen `lambda-architecture/preflight.py`; no se modificó `docker-compose.yml` ni `main_launcher.py`. El repositorio no contiene pruebas automatizadas (no se hallaron archivos, carpetas ni configuraciones de pruebas), por lo que la preservación de contratos se respalda con el contenido de los commits y no con pruebas de rutas: `NO PROBADO` en ese sentido.
- **Cambios descartados por quedar fuera de alcance:** integración en `main_launcher.py`.
- **Revisión del diff:** el diff de cada paso se revisó antes de continuar con el siguiente. Observaciones registradas: (a) `subprocess.run` con `text=True` usa la codificación local; se señaló como riesgo bajo y no se cambió porque el mensaje en español se imprimió correctamente; (b) el lector de `.env` no entiende `export NOMBRE=valor` ni comentarios al final de línea; (c) el preflight solo lee `.env`, no las variables de entorno del sistema. (d) El preflight exige las ocho variables en `.env`, pero el código define valores por defecto para siete (`KAFKA_BROKER` `localhost:9092`, `KAFKA_TOPIC_RAW` `ecg_raw`, `MLFLOW_URI` `http://localhost:5001`, `DB_HOST` `localhost`, `DB_PORT` `5432`, `DB_NAME` `medical_iot`, `DB_USER` `admin`; `DB_PASSWORD` sin valor por defecto observado). Por tanto el preflight es más estricto que el comportamiento real de los scripts: una variable "faltante" puede no impedir el arranque. Los puntos (b), (c) y (d) quedan como límites; no se corrigieron en esta iteración.

### 5.2 Pruebas y comprobaciones

| Comando o paso reproducible | Entorno | Resultado esperado | Resultado observado | Evidencia/archivo | Estado |
|---|---|---|---|---|---|
| `python -m py_compile .\preflight.py` (desde `lambda-architecture`) | Windows 10 Pro, Python 3.12.1 | Sin errores de sintaxis | `py_compile=0`; además `python -m compileall -q batch data_sources serving streaming main_launcher.py` dio `compileall=0` (solo valida sintaxis) | Salida del agente (Apéndice E) | PASA |
| `python .\preflight.py` (paso 1) | Docker detenido | Error de daemon con el comando fallido; código 1 | Muestra `$ docker ps`, el error de `dockerDesktopLinuxEngine` y "termino con codigo 1"; sin `Traceback` | Apéndice A | PASA |
| `python .\preflight.py` y bucle con `Test-NetConnection` a `localhost` (paso 2) | Stack detenido | Cinco puertos "sin respuesta" en ambos métodos; código 1 | Coinciden los cinco; código de salida 1 | Apéndice B | PASA |
| `python .\preflight.py` sin `.env` (paso 3) | Stack detenido; `.env` ausente | Error de `.env` ausente, ocho variables faltantes sin valores; código 1 | Coincide; código de salida 1 | Apéndice C | PASA |
| `validate_env_values` con `DB_USER`/`DB_PASSWORD` como placeholders, en memoria | Python 3.12.1 | Dos placeholders señalados y seis variables ausentes | Coincide | Apéndice D | PASA |
| Lectura real de un `.env` temporal con placeholders | Windows 10 Pro | Placeholders señalados desde el archivo | No se ejecutó | Ninguna | NO PROBADO |
| Preflight con stack activo (Docker Desktop operativo) | Docker Desktop activo | Puertos abiertos informados como "abierto"; código 0 si todo pasa | No se ejecutó; el daemon no estuvo disponible | Ninguna | NO PROBADO |
| `git show --stat --oneline` de los tres commits | Repositorio local | Solo `lambda-architecture/preflight.py` | Confirmado en los tres: `e2a5244` (58 inserciones), `4d2daba` (26 inserciones, 1 borrado), `d7d8690` (67 inserciones, 1 borrado) | Apéndice E | PASA |

Las pruebas anteriores son comprobaciones manuales ejecutadas en el host. No hay pruebas automatizadas, y ninguna prueba de integración con servicios reales estuvo disponible.

### 5.3 Portabilidad y diferencias entre sistemas operativos

No se realizaron cambios de portabilidad. El único entorno probado fue Windows 10 Pro 10.0.19045 con Python 3.12.1 y PowerShell. El comportamiento en otros sistemas operativos o con Docker en WSL/VM: `NO PROBADO`. No se afirma compatibilidad más allá del entorno indicado.

## 6. Uso del agente de LLM

| Tarea solicitada | Qué contexto/instrucción le diste | Qué generó o modificó | Qué verificaste y qué corregiste |
|---|---|---|---|
| Plan del preflight (sin editar) | `AVANCE_SABADO.md` y `CONTEXTO.md`; restricciones de `AGENTS.md`; alcance de tres pasos | Plan con archivos, commits y comandos de prueba | que los 3 pasos se realizaran en orden sin que el agente se saliera del plan |
| Comparar commits | Instrucción de listar los commits posteriores a `08bb810` | Tres commits nuevos, solo `AVANCE_SABADO.md`; raíz Git en `implementacion lambda` | que en los commits solo se agregaran las modificaciones pertinentes sin subir arquivos inecesarios |
| Paso 1: Docker | Aprobación del plan; un solo paso | `preflight.py` (commit `e2a5244`) | Revisión del diff y ejecución con Docker detenido |
| Paso 2: puertos | Instrucciones de `localhost`, timeout y mensaje de "abierto" | `check_ports` (commit `4d2daba`) | Contraste con `Test-NetConnection` |
| Paso 3: `.env` | Instrucciones de solo lectura, sin imprimir valores y con función pura | `validate_env_values` y `read_env_values` (commit `d7d8690`) | Revisión del diff; prueba de la función pura; ejecución sin `.env` |

- **Una sugerencia del agente que acepté:** dividir en pasos el avance del desarrollo del preflight para evitar sobre avances inesesarios del propio agente
- **Una sugerencia que adapté o rechacé:** no se aplicó el cambio opcional de codificación en `subprocess.run`.
- **Cómo comprobé que el agente trabajó sobre mi repositorio y versión:** el agente reportó rama `agente`, el commit y la ruta del repositorio; yo lo contrasté con `git --no-pager log --oneline` y `git --no-pager show --stat --oneline HEAD`.
- **Información que no se compartió con el agente:** no existe `.env`, por lo que no hubo credenciales que compartir; el preflight no imprime valores de variables.
- **Nota de transparencia:** los commits incluyen el trailer `Co-authored-by: Copilot`, que añadió el agente.

## 7. Reflexión individual

Responde con ejemplos de tu trabajo. Hechos que pueden ayudarte a recordar, no respuestas:

1. **¿Qué entendiste sobre la arquitectura que no tenías claro antes?** la diferencia entre que un puerto responda y que el servicio funcione ademas de qué componentes dependen de `.env`.
2. **¿Qué decisión de diseño tomaste o defendiste personalmente?** que el script sea independiente a en cambio integrarlo en `main_launcher.py`.
3. **¿Qué evidencia te permite decir que la mejora funciona o qué te impide afirmarlo todavía?**  todas las pruebas fueron con el stack detenido. ya que el docker paracia fallar por un tema de la configuracion de la virtualizacion en la bios de mi equipo
4. **¿Qué límite o riesgo arquitectónico revisarías en una siguiente iteración?** la validación exige las ocho variables, pero el código tiene valores por defecto para siete y qué significa "faltante" en cada caso.
5. **¿Qué harías distinto al trabajar con un agente la próxima vez?** que este realice un reporte o archivo en el proyecto donde indique lo que modifico y explique que cambios mejora o el como manejo los promts antes de actuar.

## 8. Reproducción y archivos de entrega

1. **Prerrequisitos y versiones:** Windows 10 Pro, Python 3.12.1, Git. Docker CLI es opcional para esta comprobación: sin Docker el script informa el error.
2. **Preparación:** clonar el repositorio y cambiar a la rama `agente` en el commit `d7d8690`. No se requiere `.env` para la comprobación principal.
3. **Directorio y comando:**
   ```powershell
   Set-Location '<ruta del repositorio>\lambda-architecture'
   python .\preflight.py
   "codigo_salida=$LASTEXITCODE"
   ```
4. **Señal del resultado esperado:** con el stack detenido y sin `.env`: error de Docker con el comando, cinco puertos "sin respuesta", `.env` ausente con ocho variables faltantes y `codigo_salida=1`.
5. **Cómo detener o limpiar:** no aplica; el script no inicia procesos ni crea archivos.
6. **Límites o pasos que no se pudieron reproducir:** comportamiento con Docker activo y con un `.env` real: `NO PROBADO`.

### Lista de archivos enlazados

- [Código del preflight](../../preflight.py)
- [Propuesta y vistas iniciales](AVANCE_SABADO.md)
- [Contexto](CONTEXTO.md) (sin seguimiento al momento de redactar; el enlace funciona una vez que el archivo esté commiteado)
- Pruebas y evidencias: `PRUEBAS.md` no existe; las salidas observadas están en el apéndice de este reporte
- Commit final de la mejora: [`d7d8690`](https://github.com/EldiegoGDL/Implementaci-n-de-Lambda/commit/d7d8690b7ea181b6b915340c552df8ac96d9323c)
- Commits anteriores: [`e2a5244`](https://github.com/EldiegoGDL/Implementaci-n-de-Lambda/commit/e2a5244e3ccd13c816134954af887e9b83934d6e) y [`4d2daba`](https://github.com/EldiegoGDL/Implementaci-n-de-Lambda/commit/4d2dabab470a077b1fbccc1721b15af19089ee39)

## 9. Lista de revisión antes de entregar

- [x] El reporte identifica el commit final y el entorno realmente usado.
- [x] La vista estática muestra responsabilidades y dependencias rastreables al código.
- [x] La vista física separa los nodos/entornos reales y no confunde componente con contenedor Docker.
- [x] La vista dinámica explica un escenario observable en tiempo de ejecución.
- [x] Las tres vistas describen la misma versión y usan nombres coherentes.
- [x] Cada caja y relación importante tiene evidencia o está marcada como pendiente/inferencia.
- [x] La mejora y sus exclusiones están delimitadas.
- [x] Los criterios de aceptación se relacionan con pruebas ejecutadas.
- [x] Los resultados no probados y las limitaciones se declaran claramente.
- [x] Los cambios previos del repositorio se conservaron y los cambios propios se identifican.
- [x] Revisé personalmente los diagramas, el diff, las pruebas y las conclusiones.
- [x] El reporte incluye mi análisis individual aunque la implementación sea compartida.

## Apéndice: salidas observadas

**A. Paso 1, Docker detenido**
```
$ docker ps
stderr:
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: El sistema no puede encontrar el archivo especificado.
ERROR: 'docker ps' termino con codigo 1.
```

**B. Paso 2, puertos (script y `Test-NetConnection` coinciden; código de salida 1)**
```
localhost:9092: sin respuesta
localhost:5432: sin respuesta
localhost:5001: sin respuesta
localhost:8000: sin respuesta
localhost:3000: sin respuesta
```

**C. Paso 3, `.env` ausente (código de salida 1)**
```
ERROR: no existe el archivo .env junto a preflight.py: C:\Users\Usuario\OneDrive\Escritorio\implementacion lambda\lambda-architecture\.env
Configuracion .env:
- Falta la variable requerida: KAFKA_BROKER
- Falta la variable requerida: KAFKA_TOPIC_RAW
- Falta la variable requerida: MLFLOW_URI
- Falta la variable requerida: DB_HOST
- Falta la variable requerida: DB_PORT
- Falta la variable requerida: DB_NAME
- Falta la variable requerida: DB_USER
- Falta la variable requerida: DB_PASSWORD
codigo_salida=1
```

**D. `validate_env_values` con placeholders en memoria**
```
Falta la variable requerida: KAFKA_BROKER
Falta la variable requerida: KAFKA_TOPIC_RAW
Falta la variable requerida: MLFLOW_URI
Falta la variable requerida: DB_HOST
Falta la variable requerida: DB_PORT
Falta la variable requerida: DB_NAME
Valor placeholder no valido para: DB_USER
Valor placeholder no valido para: DB_PASSWORD
```

**E. Datos de entorno y commits (salida del agente, 2026-12-03)**
```
d7d8690b7ea181b6b915340c552df8ac96d9323c 2026-12-03 14:52:56 -0600 Validate preflight environment
4d2dabab470a077b1fbccc1721b15af19089ee39 2026-12-03 14:45:47 -0600 Check local service ports
e2a5244e3ccd13c816134954af887e9b83934d6e 2026-12-03 14:38:16 -0600 Add Docker daemon preflight
08bb8100315bd99315f0f66ce3b24c83d67a2de5 2026-11-21 13:11:02 -0600 incorporacion del agente reintento 2
Python 3.12.1 | virtualenv: False | PowerShell 5.1.19041.6456
py_compile=0 | compileall=0
git status: ## agente...origin/agente ; sin seguimiento: CONTEXTO.md y REPORTE_INDIVIDUAL.md
```
