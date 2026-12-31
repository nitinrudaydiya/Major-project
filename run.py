"""Simple one-command launcher for LocalFix.

Usage:
    python run.py
"""

from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
VENV_PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"


def _ensure_venv_python() -> None:
    """Re-exec inside .venv automatically if launched with global python."""
    if not VENV_PYTHON.exists():
        return
    try:
        current = Path(sys.executable).resolve()
        target = VENV_PYTHON.resolve()
        if current != target:
            raise SystemExit(subprocess.call([str(target), str(Path(__file__).resolve()), *sys.argv[1:]]))
    except OSError:
        pass


def main() -> None:
    _ensure_venv_python()

    env_file = ROOT / ".env"
    env_example = ROOT / ".env.example"
    if not env_file.exists() and env_example.exists():
        shutil.copyfile(env_example, env_file)
        print("[LocalFix] Created .env from .env.example")

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    import uvicorn

    print("\n====================================================")
    print("  LOCALFIX Home Services Marketplace")
    print("  Website:  http://127.0.0.1:8000/index.html")
    print("  API Docs: http://127.0.0.1:8000/docs")
    print("  Demo Logins:")
    print("    Customer: customer@localfix.com / Customer@123")
    print("    Provider: cooltech@localfix.com / Provider@123")
    print("    Admin:    admin@localfix.com    / Admin@123")
    print("====================================================\n")

    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()
