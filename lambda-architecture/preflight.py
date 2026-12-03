from pathlib import Path
import socket
import subprocess
import sys


DOCKER_TIMEOUT_SECONDS = 10
PORT_TIMEOUT_SECONDS = 1
PORTS = (9092, 5432, 5001, 8000, 3000)
CRITICAL_ENV_VARS = (
    "KAFKA_BROKER",
    "KAFKA_TOPIC_RAW",
    "MLFLOW_URI",
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
)
PLACEHOLDER_VALUES = {"tu_usuario_aqui", "tu_password_aqui"}


def _print_output(label, output):
    if output:
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        print(f"{label}:\n{output.rstrip()}")


def check_docker_daemon():
    command = ["docker", "ps"]
    print("$ docker ps")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=DOCKER_TIMEOUT_SECONDS,
            check=False,
        )
    except FileNotFoundError as error:
        print(f"ERROR: no se pudo ejecutar 'docker ps': {error}")
        return 1
    except subprocess.TimeoutExpired as error:
        print(
            "ERROR: 'docker ps' excedio el tiempo limite "
            f"de {DOCKER_TIMEOUT_SECONDS} segundos."
        )
        _print_output("stdout", error.stdout)
        _print_output("stderr", error.stderr)
        return 1
    except OSError as error:
        print(f"ERROR: no se pudo ejecutar 'docker ps': {error}")
        return 1

    _print_output("stdout", result.stdout)
    _print_output("stderr", result.stderr)

    if result.returncode != 0:
        print(f"ERROR: 'docker ps' termino con codigo {result.returncode}.")
        return result.returncode

    print("'docker ps' respondio correctamente.")
    return 0


def check_ports():
    all_open = True

    for port in PORTS:
        try:
            with socket.create_connection(
                ("localhost", port),
                timeout=PORT_TIMEOUT_SECONDS,
            ):
                print(
                    f"localhost:{port}: abierto "
                    "(conexion TCP; no confirma que el servicio funcione)"
                )
        except OSError:
            print(f"localhost:{port}: sin respuesta")
            all_open = False

    return all_open


def validate_env_values(values):
    errors = []

    for name in CRITICAL_ENV_VARS:
        value = values.get(name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"Falta la variable requerida: {name}")
        elif value.strip().casefold() in PLACEHOLDER_VALUES:
            errors.append(f"Valor placeholder no valido para: {name}")

    return errors


def read_env_values():
    env_path = Path(__file__).resolve().with_name(".env")
    values = {}

    try:
        with env_path.open("r", encoding="utf-8-sig") as env_file:
            for line in env_file:
                stripped_line = line.strip()
                if not stripped_line or stripped_line.startswith("#"):
                    continue

                name, separator, value = stripped_line.partition("=")
                if not separator:
                    continue

                name = name.strip()
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    value = value[1:-1]
                if name:
                    values[name] = value
    except FileNotFoundError:
        print(f"ERROR: no existe el archivo .env junto a preflight.py: {env_path}")
        return None
    except OSError as error:
        print(f"ERROR: no se pudo leer .env: {error}")
        return None

    return values


def main():
    docker_status = check_docker_daemon()
    ports_open = check_ports()
    env_values = read_env_values()
    env_errors = validate_env_values(env_values if env_values is not None else {})
    if env_errors:
        print("Configuracion .env:")
        for error in env_errors:
            print(f"- {error}")
    elif env_values is not None:
        print("Configuracion .env: valida.")

    env_valid = env_values is not None and not env_errors
    return 0 if docker_status == 0 and ports_open and env_valid else 1


if __name__ == "__main__":
    sys.exit(main())
