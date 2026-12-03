"""Day 1 check script: verify all 4 free public APIs return live JSON data."""

from pathlib import Path
import sys

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

HEADERS = {"User-Agent": "GameDealsTracker/1.0"}
TIMEOUT = 15


def main() -> int:
    print("=" * 65)
    print("Day 1 Public API Verification (CheapShark, GamerPower, Frankfurter)")
    print("=" * 65)

    all_ok = True
    usd_to_thb = 34.5
    store_map: dict[str, str] = {}

    # 1. Frankfurter FX API
    print("\n[1/4] Testing Frankfurter FX API (USD -> THB)...")
    try:
        r_fx = requests.get(
            "https://api.frankfurter.app/latest?from=USD&to=THB",
            timeout=TIMEOUT,
            headers=HEADERS,
        )
        r_fx.raise_for_status()
        fx_data = r_fx.json()
        usd_to_thb = float(fx_data["rates"]["THB"])
        rate_date = fx_data.get("date", "unknown")
        print(f"  OK (HTTP {r_fx.status_code}) | 1 USD = {usd_to_thb:.2f} THB (date: {rate_date})")
    except Exception as exc:
        all_ok = False
        print(f"  FAILED: {exc}")

    # 2. CheapShark Stores API
    print("\n[2/4] Testing CheapShark Stores API...")
    try:
        r_stores = requests.get(
            "https://www.cheapshark.com/api/1.0/stores",
            timeout=TIMEOUT,
            headers=HEADERS,
        )
        r_stores.raise_for_status()
        stores_data = r_stores.json()
        active_stores = [s for s in stores_data if s.get("isActive")]
        for s in stores_data:
            store_map[str(s.get("storeID", ""))] = str(s.get("storeName", ""))
        sample_names = ", ".join(s.get("storeName", "?") for s in active_stores[:5])
        print(
            f"  OK (HTTP {r_stores.status_code}) | Active stores: {len(active_stores)} "
            f"(sample: {sample_names})"
        )
    except Exception as exc:
        all_ok = False
        print(f"  FAILED: {exc}")

    # 3. CheapShark Deals API
    print("\n[3/4] Testing CheapShark Deals API...")
    try:
        r_deals = requests.get(
            "https://www.cheapshark.com/api/1.0/deals?pageSize=5&sortBy=Deal%20Rating&onSale=1",
            timeout=TIMEOUT,
            headers=HEADERS,
        )
        r_deals.raise_for_status()
        deals_data = r_deals.json()
        print(f"  OK (HTTP {r_deals.status_code}) | Returned {len(deals_data)} top deals:")
        for idx, deal in enumerate(deals_data[:3], start=1):
            title = deal.get("title", "Unknown")
            store_id = str(deal.get("storeID", ""))
            store_name = store_map.get(store_id, f"Store #{store_id}")
            sale_usd = float(deal.get("salePrice", 0) or 0)
            sale_thb = sale_usd * usd_to_thb
            savings = float(deal.get("savings", 0) or 0)
            steam_pct = deal.get("steamRatingPercent", "N/A")
            print(
                f"    {idx}. {title} [{store_name}] | "
                f"${sale_usd:.2f} (~{sale_thb:,.0f} THB) | -{savings:.0f}% | Steam: {steam_pct}%"
            )
    except Exception as exc:
        all_ok = False
        print(f"  FAILED: {exc}")

    # 4. GamerPower Giveaways API
    print("\n[4/4] Testing GamerPower Giveaways API (PC Games)...")
    try:
        r_gp = requests.get(
            "https://www.gamerpower.com/api/giveaways?platform=pc&type=game",
            timeout=TIMEOUT,
            headers=HEADERS,
        )
        r_gp.raise_for_status()
        gp_data = r_gp.json()
        active_gp = [g for g in gp_data if g.get("status") == "Active"]
        print(
            f"  OK (HTTP {r_gp.status_code}) | Total PC game giveaways: {len(gp_data)} "
            f"(Active: {len(active_gp)})"
        )
        for idx, item in enumerate(active_gp[:3], start=1):
            print(
                f"    {idx}. {item.get('title', 'Unknown')} | "
                f"Worth: {item.get('worth', 'N/A')} | Ends: {item.get('end_date', 'N/A')}"
            )
    except Exception as exc:
        all_ok = False
        print(f"  FAILED: {exc}")

    print("\n" + "=" * 65)
    if all_ok:
        print("RESULT: ALL 4 PUBLIC APIS PASSED!")
        return 0

    print("RESULT: ONE OR MORE APIS FAILED.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
