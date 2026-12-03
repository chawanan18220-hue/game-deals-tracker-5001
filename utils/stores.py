"""CheapShark store ID mapping helpers."""

import requests

CHEAPSHARK_STORES_URL = "https://www.cheapshark.com/api/1.0/stores"

FALLBACK_STORE_MAP: dict[str, str] = {
    "1": "Steam",
    "2": "GamersGate",
    "3": "GreenManGaming",
    "4": "Amazon",
    "6": "Direct2Drive",
    "7": "GOG",
    "8": "Origin / EA App",
    "11": "Humble Store",
    "13": "Ubisoft Connect",
    "15": "Fanatical",
    "21": "WinGameStore",
    "23": "GameBillet",
    "24": "Voidu",
    "25": "Epic Games Store",
    "27": "Gamesplanet",
    "28": "Gamesload",
    "29": "2Game",
    "30": "IndieGala",
    "31": "Blizzard Shop",
    "33": "DLGamer",
    "34": "Noctre",
    "35": "DreamGame",
}


def fetch_store_map(timeout: int = 10) -> dict[str, str]:
    """Fetch active CheapShark stores and merge with fallback static mapping."""
    store_map = dict(FALLBACK_STORE_MAP)
    try:
        response = requests.get(
            CHEAPSHARK_STORES_URL,
            timeout=timeout,
            headers={"User-Agent": "GameDealsTracker/1.0"},
        )
        response.raise_for_status()
        stores = response.json()
        for store in stores:
            store_id = str(store.get("storeID", "")).strip()
            store_name = str(store.get("storeName", "")).strip()
            if store_id and store_name:
                store_map[store_id] = store_name
    except Exception:
        pass

    return store_map


def get_store_name(store_id: str | int, store_map: dict[str, str] | None = None) -> str:
    """Resolve a CheapShark storeID to a human-readable store name."""
    mapping = store_map if store_map is not None else FALLBACK_STORE_MAP
    key = str(store_id).strip()
    return mapping.get(key, f"Store #{key}")
