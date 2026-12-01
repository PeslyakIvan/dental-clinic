#!/usr/bin/env python3
"""
One-command local launcher (no Docker).
Runs users, appointments, billing services and gateway on localhost ports
using SQLite databases per service.
"""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv"
IS_WINDOWS = os.name == "nt"
VENV_PYTHON = VENV_DIR / ("Scripts/python.exe" if IS_WINDOWS else "bin/python")

SERVICES = [
    {
        "name": "users-service",
        "cwd": ROOT / "services" / "users-service",
        "requirements": ROOT / "services" / "users-service" / "requirements.txt",
        "cmd": [str(VENV_PYTHON), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8001"],
        "health": "http://127.0.0.1:8001/health",
    },
    {
        "name": "appointments-service",
        "cwd": ROOT / "services" / "appointments-service",
        "requirements": ROOT / "services" / "appointments-service" / "requirements.txt",
        "cmd": [str(VENV_PYTHON), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8002"],
        "health": "http://127.0.0.1:8002/health",
    },
    {
        "name": "billing-service",
        "cwd": ROOT / "services" / "billing-service",
        "requirements": ROOT / "services" / "billing-service" / "requirements.txt",
        "cmd": [str(VENV_PYTHON), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8003"],
        "health": "http://127.0.0.1:8003/health",
    },
    {
        "name": "gateway",
        "cwd": ROOT / "gateway",
        "requirements": ROOT / "gateway" / "requirements.txt",
        "cmd": [str(VENV_PYTHON), "-m", "app.main"],
        "health": "http://127.0.0.1:5000/health",
    },
]


def log(msg: str):
    print(msg, flush=True)


def run(cmd: list[str], cwd: Path | None = None, env: dict | None = None):
    log(f"$ {' '.join(cmd)}")
    subprocess.check_call(cmd, cwd=str(cwd) if cwd else None, env=env)


def ensure_venv():
    if VENV_PYTHON.exists():
        return
    log("[setup] Creating virtual environment .venv ...")
    run([sys.executable, "-m", "venv", str(VENV_DIR)])


def ensure_dependencies():
    ensure_venv()
    run([str(VENV_PYTHON), "-m", "pip", "install", "--upgrade", "pip"])
    for svc in SERVICES:
        log(f"[setup] Installing dependencies for {svc['name']} ...")
        req_path = svc["requirements"]
        try:
            run([str(VENV_PYTHON), "-m", "pip", "install", "-r", str(req_path)])
        except subprocess.CalledProcessError:
            # Local no-Docker mode uses SQLite; psycopg2-binary may have no wheel for some Python versions.
            log(f"[warn] Bulk install failed for {svc['name']}, retrying package-by-package...")
            for raw in req_path.read_text(encoding="utf-8").splitlines():
                pkg = raw.strip()
                if not pkg or pkg.startswith("#"):
                    continue
                try:
                    run([str(VENV_PYTHON), "-m", "pip", "install", pkg])
                except subprocess.CalledProcessError as e:
                    if "psycopg2" in pkg.lower():
                        log(f"[warn] Skipping {pkg} (not needed for SQLite local mode): {e}")
                        continue
                    # Compatibility fallback for newer Python versions (e.g. 3.14)
                    base_name = pkg.split("==")[0].split(">=")[0].split("<=")[0].split("[")[0].strip()
                    log(f"[warn] Retrying {pkg} as {base_name} (unpinned) for Python compatibility...")
                    run([str(VENV_PYTHON), "-m", "pip", "install", base_name])


def ensure_env_file():
    env_path = ROOT / ".env"
    if env_path.exists():
        log("[setup] .env already exists, leaving as-is.")
        return

    example = ROOT / ".env.local.example"
    if example.exists():
        shutil.copyfile(example, env_path)
        log("[setup] Created .env from .env.local.example")
        return

    env_path.write_text(
        "\n".join(
            [
                "DB_ENGINE=sqlite",
                "JWT_SECRET=local-dev-secret",
                "JWT_ALGORITHM=HS256",
                "JWT_EXPIRE_MINUTES=480",
                "INTERNAL_API_KEY=internal-dev-key",
                "USERS_SERVICE_URL=http://127.0.0.1:8001",
                "APPOINTMENTS_SERVICE_URL=http://127.0.0.1:8002",
                "BILLING_SERVICE_URL=http://127.0.0.1:8003",
                "GATEWAY_SECRET_KEY=local-gateway-secret",
                "GATEWAY_PORT=5000",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    log("[setup] Created default .env")


def load_env_file() -> dict[str, str]:
    env = os.environ.copy()
    env_path = ROOT / ".env"
    if not env_path.exists():
        return env
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env.setdefault(k.strip(), v.strip())
    return env


def wait_for_health(url: str, timeout: float = 60.0) -> bool:
    import urllib.request

    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if 200 <= r.status < 300:
                    return True
        except Exception:
            pass
        time.sleep(1)
    return False


def stop_processes(procs: list[subprocess.Popen]):
    for p in procs:
        if p.poll() is None:
            try:
                if IS_WINDOWS:
                    p.terminate()
                else:
                    p.send_signal(signal.SIGTERM)
            except Exception:
                pass
    deadline = time.time() + 10
    for p in procs:
        if p.poll() is None:
            try:
                p.wait(timeout=max(0, deadline - time.time()))
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass


def main():
    ensure_env_file()
    ensure_dependencies()
    base_env = load_env_file()
    # Force local SQLite mode unless explicitly overridden by user in .env
    base_env.setdefault("DB_ENGINE", "sqlite")
    base_env.setdefault("USERS_SERVICE_URL", "http://127.0.0.1:8001")
    base_env.setdefault("APPOINTMENTS_SERVICE_URL", "http://127.0.0.1:8002")
    base_env.setdefault("BILLING_SERVICE_URL", "http://127.0.0.1:8003")
    base_env.setdefault("GATEWAY_PORT", "5000")
    base_env["PYTHONUNBUFFERED"] = "1"

    logs_dir = ROOT / ".local-logs"
    logs_dir.mkdir(exist_ok=True)

    procs: list[subprocess.Popen] = []
    log_files = []
    try:
        for svc in SERVICES:
            log_path = logs_dir / f"{svc['name']}.log"
            lf = open(log_path, "w", encoding="utf-8")
            log_files.append(lf)
            env = base_env.copy()
            # Ensure sqlite default path per service by cwd (configs already point there)
            p = subprocess.Popen(
                svc["cmd"],
                cwd=str(svc["cwd"]),
                env=env,
                stdout=lf,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if IS_WINDOWS else 0,
            )
            procs.append(p)
            log(f"[run] Started {svc['name']} (pid={p.pid}), log: {log_path}")

        log("\n[wait] Waiting for health checks ...")
        all_ok = True
        for svc in SERVICES:
            ok = wait_for_health(svc["health"], timeout=90)
            status = "OK" if ok else "FAIL"
            log(f"  - {svc['name']}: {status} ({svc['health']})")
            all_ok = all_ok and ok
            if not ok:
                # show tail of log for failed service
                log_path = logs_dir / f"{svc['name']}.log"
                if log_path.exists():
                    lines = log_path.read_text(encoding="utf-8", errors="ignore").splitlines()[-40:]
                    log(f"    --- tail {log_path.name} ---")
                    for line in lines:
                        log(f"    {line}")

        if not all_ok:
            raise RuntimeError("Some services failed to start. Check .local-logs/*.log")

        log("\n" + "=" * 72)
        log("Stomatology microservices are running locally (no Docker).")
        log("UI:          http://127.0.0.1:5000")
        log("Users API:   http://127.0.0.1:8001/docs")
        log("Appts API:   http://127.0.0.1:8002/docs")
        log("Billing API: http://127.0.0.1:8003/docs")
        log("Login:       admin / admin123")
        log("Doctor:      doctor / doctor123")
        log("Logs:        .local-logs/")
        log("Press Ctrl+C to stop all services.")
        log("=" * 72 + "\n")

        while True:
            for name, p in zip([s["name"] for s in SERVICES], procs):
                code = p.poll()
                if code is not None:
                    raise RuntimeError(f"{name} exited unexpectedly with code {code}. See .local-logs/{name}.log")
            time.sleep(2)
    except KeyboardInterrupt:
        log("\n[stop] Ctrl+C received, stopping services...")
    except Exception as e:
        log(f"\n[error] {e}")
        raise
    finally:
        stop_processes(procs)
        for lf in log_files:
            try:
                lf.close()
            except Exception:
                pass
        log("[stop] All services stopped.")


if __name__ == "__main__":
    main()
