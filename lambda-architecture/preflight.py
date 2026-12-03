import subprocess
import sys


DOCKER_TIMEOUT_SECONDS = 10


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


def main():
    return check_docker_daemon()


if __name__ == "__main__":
    sys.exit(main())
