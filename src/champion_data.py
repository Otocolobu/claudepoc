import json
import requests
from pathlib import Path
from PIL import Image
from src.utils import get_app_dir

DATA_DIR = get_app_dir() / "data"
ICONS_DIR = DATA_DIR / "icons"
CHAMPIONS_CACHE = DATA_DIR / "champions.json"
VERSION_CACHE = DATA_DIR / "version.txt"

DDRAGON = "https://ddragon.leagueoflegends.com"

_champions: dict = {}
_name_to_id: dict = {}   # name_en.lower() -> id
_name_ja_to_id: dict = {}  # name_ja.lower() -> id


def get_latest_version() -> str:
    if VERSION_CACHE.exists():
        v = VERSION_CACHE.read_text().strip()
        if v:
            return v
    try:
        r = requests.get(f"{DDRAGON}/api/versions.json", timeout=10)
        v = r.json()[0]
        DATA_DIR.mkdir(exist_ok=True)
        VERSION_CACHE.write_text(v)
        return v
    except Exception:
        return "14.24.1"


def get_all_champions() -> dict:
    """チャンピオン全一覧を返す。{id: {id, name_en, name_ja}}"""
    global _champions, _name_to_id
    if _champions:
        return _champions

    if CHAMPIONS_CACHE.exists():
        try:
            with open(CHAMPIONS_CACHE, "r", encoding="utf-8") as f:
                _champions = json.load(f)
            _build_name_map()
            return _champions
        except Exception:
            pass

    try:
        v = get_latest_version()
        en = requests.get(f"{DDRAGON}/cdn/{v}/data/en_US/champion.json", timeout=15).json()
        ja = requests.get(f"{DDRAGON}/cdn/{v}/data/ja_JP/champion.json", timeout=15).json()

        result = {}
        for cid, info in en["data"].items():
            ja_info = ja["data"].get(cid, {})
            result[cid] = {
                "id": cid,
                "name_en": info["name"],
                "name_ja": ja_info.get("name", info["name"]),
            }

        DATA_DIR.mkdir(exist_ok=True)
        with open(CHAMPIONS_CACHE, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        _champions = result
        _build_name_map()
        return _champions
    except Exception:
        return {}


def _build_name_map():
    global _name_to_id, _name_ja_to_id
    _name_to_id = {
        info["name_en"].lower(): cid
        for cid, info in _champions.items()
    }
    _name_ja_to_id = {
        info["name_ja"].lower(): cid
        for cid, info in _champions.items()
    }


def get_name_en(display_name: str) -> str:
    """Live Client の championName（英語・日本語どちらも可）を英語表示名に変換する。
    メモのキーとして使用するため、言語によらず一意な英語名を返す。"""
    if not _champions:
        get_all_champions()
    key = display_name.lower()
    # 英語名で検索
    cid = _name_to_id.get(key)
    if cid:
        return _champions[cid]["name_en"]
    # 日本語名で検索
    cid = _name_ja_to_id.get(key)
    if cid:
        return _champions[cid]["name_en"]
    # フォールバック: そのまま返す
    return display_name


def get_champion_id_from_name(display_name: str) -> str:
    """英語・日本語どちらの championName からも Data Dragon ID に変換する。"""
    if not _champions:
        get_all_champions()
    key = display_name.lower()
    cid = _name_to_id.get(key) or _name_ja_to_id.get(key)
    if cid:
        return cid
    return display_name.replace(" ", "").replace("'", "").replace("&", "")


def download_champion_icon(champion_id: str):
    """アイコンをディスクにダウンロード。バックグラウンドスレッドから呼び出し可能。"""
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    path = ICONS_DIR / f"{champion_id}.png"
    if path.exists():
        return
    try:
        v = get_latest_version()
        url = f"{DDRAGON}/cdn/{v}/img/champion/{champion_id}.png"
        r = requests.get(url, timeout=10)
        path.write_bytes(r.content)
    except Exception:
        pass


def load_champion_icon(champion_id: str, size: int = 64) -> "Image.Image | None":
    """ディスクキャッシュからアイコンを PIL Image として読み込む。"""
    path = ICONS_DIR / f"{champion_id}.png"
    if not path.exists():
        return None
    try:
        img = Image.open(path).convert("RGBA")
        return img.resize((size, size), Image.LANCZOS)
    except Exception:
        return None
