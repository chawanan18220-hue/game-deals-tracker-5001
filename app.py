"""Main Streamlit page: Hot Deals Explorer (MongoDB NoSQL + Snowflake SQL + Make.com)."""

import pandas as pd
import streamlit as st

from utils.db import get_db_name, is_mongo_configured, ping_mongodb
from utils.db_sql import (
    EXPECTED_TABLES,
    add_wishlist_alert,
    create_user,
    get_snowflake_config,
    get_table_counts,
    is_sql_configured,
    list_sql_tables,
    ping_sql,
)
from utils.make_webhook import is_webhook_configured
from utils.stores import get_store_name
from utils.ui_helpers import (
    clear_all_caches,
    load_automation_logs,
    load_deals,
    load_fx_rate,
    load_giveaways,
    load_store_map,
    load_users,
    render_sidebar_footer,
    safe_float,
    safe_int,
)

st.set_page_config(
    page_title="Game Deals & Wishlist Tracker",
    page_icon="🎮",
    layout="wide",
)

DEFAULT_EMAIL_FALLBACK = "chawanan.18220@gmail.com"


def main() -> None:
    st.title("🔥 Hot PC Game Deals Explorer")
    st.caption(
        "รวมดีลเกม PC ลดราคาจาก MongoDB Atlas (NoSQL) ผสานชื่อร้านและค่าเงินบาทจาก Snowflake (SQL) อัปเดตอัตโนมัติด้วย Make.com"
    )

    deals = load_deals(limit=100)
    giveaways = load_giveaways(limit=50)
    fx = load_fx_rate()
    thb_rate = safe_float(fx.get("usd_to_thb"), 34.5)
    store_map = load_store_map()

    # --- Top 4 KPIs ---
    k1, k2, k3, k4 = st.columns(4)
    max_savings = max((safe_float(d.get("savings_pct")) for d in deals), default=0.0)
    active_giveaways = [g for g in giveaways if str(g.get("status", "")).lower() == "active"]

    k1.metric("ดีลเกมลดราคา (MongoDB)", f"{len(deals)} เกม")
    k2.metric("ส่วนลดสูงสุดวันนี้", f"-{max_savings:.0f}%")
    k3.metric("เกมแจกฟรี Active", f"{len(active_giveaways)} เกม")
    k4.metric(
        "อัตราแลกเปลี่ยน (Snowflake)",
        f"฿{thb_rate:.2f} / $1",
        help=f"ข้อมูลวันที่: {fx.get('rate_date') or 'ค่าเริ่มต้น'}",
    )

    # --- Build enriched DataFrame for filtering ---
    enriched: list[dict] = []
    for d in deals:
        sale_usd = safe_float(d.get("sale_price_usd"))
        normal_usd = safe_float(d.get("normal_price_usd"))
        enriched.append(
            {
                **d,
                "store_name": get_store_name(d.get("store_id", ""), store_map),
                "sale_usd": sale_usd,
                "normal_usd": normal_usd,
                "sale_thb": round(sale_usd * thb_rate, 2),
                "savings": safe_float(d.get("savings_pct")),
                "deal_rating_num": safe_float(d.get("deal_rating")),
                "steam_pct": safe_int(d.get("steam_rating_percent")),
                "metacritic": safe_int(d.get("metacritic_score")),
            }
        )

    # --- Sidebar Filters ---
    st.sidebar.header("🔍 ตัวกรองดีลเกม")
    search_q = st.sidebar.text_input("ค้นหาชื่อเกม", placeholder="เช่น Suicide Squad, Batman...")

    available_stores = sorted({item["store_name"] for item in enriched})
    selected_stores = st.sidebar.multiselect(
        "ร้านค้า (อ้างอิงจาก Snowflake STORES)",
        options=available_stores,
        default=available_stores,
    )

    max_price_in_data = max((item["sale_thb"] for item in enriched), default=2000.0)
    slider_ceiling = max(500, int((max_price_in_data // 100 + 2) * 100))
    max_budget_thb = st.sidebar.slider(
        "งบประมาณสูงสุด (บาท)",
        min_value=0,
        max_value=slider_ceiling,
        value=slider_ceiling,
        step=50,
    )

    min_discount = st.sidebar.slider("ส่วนลดขั้นต่ำ (%)", min_value=0, max_value=95, value=0, step=5)
    min_steam_pct = st.sidebar.slider(
        "คะแนนรีวิว Steam ขั้นต่ำ (%)", min_value=0, max_value=95, value=0, step=5
    )

    sort_by = st.sidebar.selectbox(
        "เรียงลำดับตาม",
        options=[
            "Deal Rating สูงสุด",
            "% ส่วนลดสูงสุด",
            "ราคาถูกสุด (บาท)",
            "คะแนน Steam สูงสุด",
        ],
    )

    render_sidebar_footer()

    # --- Apply filters ---
    filtered = []
    q_lower = search_q.strip().lower()
    for item in enriched:
        if q_lower and q_lower not in str(item.get("title", "")).lower():
            continue
        if selected_stores and item["store_name"] not in selected_stores:
            continue
        if item["sale_thb"] > max_budget_thb:
            continue
        if item["savings"] < min_discount:
            continue
        if item["steam_pct"] < min_steam_pct:
            continue
        filtered.append(item)

    if sort_by == "Deal Rating สูงสุด":
        filtered.sort(key=lambda x: x["deal_rating_num"], reverse=True)
    elif sort_by == "% ส่วนลดสูงสุด":
        filtered.sort(key=lambda x: x["savings"], reverse=True)
    elif sort_by == "ราคาถูกสุด (บาท)":
        filtered.sort(key=lambda x: x["sale_thb"])
    else:
        filtered.sort(key=lambda x: x["steam_pct"], reverse=True)

    st.divider()
    st.subheader(f"รายการดีลที่ตรงเงื่อนไข ({len(filtered)} เกม)")

    if not deals:
        st.warning(
            "ยังไม่มีข้อมูลดีลใน MongoDB — กรุณารัน Make.com Scenario 1 (`GameDeals - Daily Sync`) ก่อน"
        )
    elif not filtered:
        st.info("ไม่พบดีลที่ตรงกับตัวกรอง ลองปรับงบประมาณหรือลดเงื่อนไขในแถบซ้ายดูครับ")
    else:
        users = load_users()
        grid = st.columns(3)
        for idx, deal in enumerate(filtered):
            with grid[idx % 3]:
                with st.container(border=True):
                    thumb = deal.get("thumb")
                    if thumb:
                        st.image(thumb, width="stretch")

                    st.markdown(f"**{deal.get('title', 'Unknown Title')}**")
                    st.caption(
                        f"🏪 {deal['store_name']}  |  🏷️ ลด **-{deal['savings']:.0f}%**  |  ⭐ Rating {deal['deal_rating_num']:.1f}"
                    )

                    if deal["sale_usd"] == 0:
                        st.markdown(f"### 🆓 ฟรี! (`$0.00`) ~~${deal['normal_usd']:.2f}~~")
                    else:
                        st.markdown(
                            f"### ฿{deal['sale_thb']:,.0f} "
                            f"<span style='font-size:0.9rem;color:gray;'>(`${deal['sale_usd']:.2f}` | ปกติ ~~${deal['normal_usd']:.2f}~~)</span>",
                            unsafe_allow_html=True,
                        )

                    steam_text = deal.get("steam_rating_text") or "N/A"
                    meta_badge = f" • Metacritic: {deal['metacritic']}" if deal["metacritic"] > 0 else ""
                    st.caption(f"รีวิว Steam: {steam_text} ({deal['steam_pct']}%){meta_badge}")

                    b1, b2 = st.columns(2)
                    with b1:
                        deal_url = deal.get("deal_url")
                        if deal_url:
                            st.link_button("🛒 ไปหน้าร้าน", deal_url, width="stretch")
                    with b2:
                        deal_key = deal.get("deal_id") or str(idx)
                        if st.button("⭐ ติดตามราคา", key=f"wish_{deal_key}_{idx}", width="stretch"):
                            if not is_sql_configured():
                                st.error("ยังไม่ได้ตั้งค่า Snowflake")
                            else:
                                try:
                                    uid = (
                                        int(users[0]["user_id"])
                                        if users
                                        else create_user("Boy", DEFAULT_EMAIL_FALLBACK)
                                    )
                                    target_usd = max(deal["sale_usd"], 0.99)
                                    aid = add_wishlist_alert(
                                        uid, str(deal.get("title", "")), target_usd
                                    )
                                    clear_all_caches()
                                    st.toast(
                                        f"บันทึก '{deal.get('title')}' ลง Snowflake Wishlist (#{aid}) แล้ว!",
                                        icon="⭐",
                                    )
                                except Exception as exc:
                                    st.error(f"บันทึก Wishlist ไม่สำเร็จ: {exc}")

    # --- System Health & Recent Automation Logs Expander ---
    with st.expander("ℹ️ สถานะการเชื่อมต่อระบบ (Snowflake SQL + MongoDB NoSQL + Make.com)"):
        s1, s2, s3 = st.columns(3)
        with s1:
            if is_sql_configured():
                ok, msg = ping_sql()
                if ok:
                    cfg = get_snowflake_config()
                    tables = list_sql_tables()
                    counts = get_table_counts()
                    st.success(f"**SQL (Snowflake):** {cfg['database']} ({len(tables)}/{len(EXPECTED_TABLES)} ตาราง)")
                    st.caption(
                        f"USERS: {counts.get('users', 0)} | ALERTS: {counts.get('wishlist_alerts', 0)} | HISTORY: {counts.get('alert_history', 0)}"
                    )
                else:
                    st.error(f"**SQL (Snowflake):** {msg}")
            else:
                st.warning("**SQL (Snowflake):** ยังไม่ได้ตั้งค่า")

        with s2:
            if is_mongo_configured():
                ok, msg = ping_mongodb(cached=True)
                if ok:
                    st.success(f"**NoSQL (MongoDB):** {get_db_name()}")
                    st.caption(f"Deals: {len(deals)} | Giveaways: {len(giveaways)}")
                else:
                    st.error(f"**NoSQL (MongoDB):** {msg}")
            else:
                st.warning("**NoSQL (MongoDB):** ยังไม่ได้ตั้งค่า")

        with s3:
            if is_webhook_configured():
                st.success("**Make.com Webhook:** พร้อมใช้งาน (Scenario 1 & 2 Active)")
            else:
                st.info("**Make.com Webhook:** ยังไม่ได้ตั้งค่า URL")

        logs = load_automation_logs(limit=5)
        if logs:
            st.markdown("**ประวัติการทำงานอัตโนมัติล่าสุด (MongoDB `automation_logs`):**")
            st.dataframe(pd.DataFrame(logs), width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
