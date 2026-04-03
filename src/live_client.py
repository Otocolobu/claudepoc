import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE = "https://127.0.0.1:2999"


def _get(path: str):
    try:
        r = requests.get(f"{BASE}{path}", verify=False, timeout=2)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None


def get_active_player() -> dict | None:
    return _get("/liveclientdata/activeplayer")


def get_player_list() -> list | None:
    return _get("/liveclientdata/playerlist")


def get_opponents() -> list | None:
    """試合中なら相手チームのプレイヤーリストを返す。試合外はNone。"""
    active = get_active_player()
    if not active:
        return None

    players = get_player_list()
    if not players:
        return None

    my_name = active.get("summonerName", "")
    my_team = None
    for p in players:
        if p.get("summonerName") == my_name:
            my_team = p.get("team")
            break

    if not my_team:
        return [p for p in players if p.get("team") == "CHAOS"]

    other_team = "CHAOS" if my_team == "ORDER" else "ORDER"
    return [p for p in players if p.get("team") == other_team]
