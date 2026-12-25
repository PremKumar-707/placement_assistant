"""Python dependency checker and installer for the Placement Training App backend."""

import importlib.metadata
import subprocess
import sys
from pathlib import Path

REQUIREMENTS = [
    "fastapi>=0.115.0",
    "uvicorn>=0.30.0",
    "sqlalchemy>=2.0.0",
    "pydantic>=2.0.0",
]


def check_requirements() -> list[str]:
    missing: list[str] = []
    for req in REQUIREMENTS:
        pkg_name = req.split(">=")[0].split("==")[0].strip()
        try:
            version = importlib.metadata.version(pkg_name)
            print(f"[OK] {pkg_name} ({version})")
        except importlib.metadata.PackageNotFoundError:
            print(f"[MISSING] {req}")
            missing.append(req)
    return missing


def install_requirements(packages: list[str] | None = None) -> int:
    req_file = Path(__file__).resolve().parent / "requirements.txt"
    if packages is None and req_file.exists():
        cmd = [sys.executable, "-m", "pip", "install", "-r", str(req_file)]
    else:
        targets = packages if packages is not None else REQUIREMENTS
        if not targets:
            print("All backend requirements are already installed.")
            return 0
        cmd = [sys.executable, "-m", "pip", "install", *targets]
    return subprocess.call(cmd)


if __name__ == "__main__":
    missing = check_requirements()
    if "--check" in sys.argv:
        sys.exit(1 if missing else 0)
    if missing:
        sys.exit(install_requirements(missing))
    print("All backend requirements are satisfied.")
