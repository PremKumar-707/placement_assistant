import os
import pathlib
import json

base = pathlib.Path("C:/Users/LENOVO/Documents/prem/placement_assistant-")

# Create directories
directories = [
    base / "backend",
    base / "backend" / "app",
    base / "backend" / "app" / "routes",
    base / "backend" / "migrations",
    base / "client" / "src" / "components",
    base / "client" / "src" / "pages",
    base / "client" / "src" / "api",
    base / "client" / "public"
]

for d in directories:
    d.mkdir(parents=True, exist_ok=True)
    print(f"Created directory: {d}")