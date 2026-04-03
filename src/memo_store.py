import json
from pathlib import Path
from src.utils import get_app_dir
from src.debug_log import log


def _memo_file() -> Path:
    return get_app_dir() / "data" / "memos.json"


def load_memos() -> dict:
    f = _memo_file()
    log(f"load_memos: path={f}, exists={f.exists()}")
    if not f.exists():
        return {}
    try:
        with open(f, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        log(f"load_memos: keys={list(data.keys())}")
        return data
    except Exception as e:
        log(f"load_memos ERROR: {e}")
        return {}


def get_memo(champion_key: str) -> str:
    memos = load_memos()
    result = memos.get(champion_key, "")
    log(f"get_memo: key={repr(champion_key)}, found={bool(result)}")
    return result


def save_memo(champion_key: str, memo: str):
    f = _memo_file()
    f.parent.mkdir(exist_ok=True)
    memos = load_memos()
    memos[champion_key] = memo
    with open(f, "w", encoding="utf-8") as fp:
        json.dump(memos, fp, ensure_ascii=False, indent=2)
    log(f"save_memo: key={repr(champion_key)}, path={f}")
