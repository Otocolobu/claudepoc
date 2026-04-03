from datetime import datetime
from src.utils import get_app_dir

_path = None


def _get_path():
    global _path
    if _path is None:
        _path = get_app_dir() / "data" / "debug.log"
        _path.parent.mkdir(exist_ok=True)
    return _path


def log(msg: str):
    try:
        with open(_get_path(), "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().strftime('%H:%M:%S')} {msg}\n")
    except Exception:
        pass
