import os
from pathlib import Path


def load_env_file(*, env_path: str | Path | None = None, override: bool = False) -> None:
    base_dir = Path(__file__).resolve().parent.parent
    path = Path(env_path) if env_path is not None else base_dir / ".env"
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        value = value.strip()
        if value and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if override or key not in os.environ:
            os.environ[key] = value
