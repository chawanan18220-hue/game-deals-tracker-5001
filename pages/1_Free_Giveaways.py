"""Page 1: Free PC Game Giveaways Today (MongoDB NoSQL + Snowflake FX)."""

import streamlit as st

from utils.ui_helpers import (
    load_fx_rate,
    load_giveaways,
    parse_worth_usd,
    render_sidebar_footer,
    safe_float,
    safe_int,
)

st.set_page_config(
    page_title="Free Giveaways Today",
    page_icon="🎁",
    layout="wide",
)


def main() -> None:
    st.title("🎁 Free PC Game Giveaways Today")
    st.caption(
        "รวมเกม PC แจกฟรีประจำวันจาก GamerPower API ผ่าน Make.com เก็บลง MongoDB Atlas (`giveaways`)"
    )

    giveaways = load_giveaways(limit=50)
    fx = load_fx_rate()
    thb_rate = safe_float(fx.get("usd_to_thb"), 34.5)

    # Sidebar filters
    st.sidebar.header("🔍 ค้นหาเกมแจกฟรี")
    search_q = st.sidebar.text_input("ค้นหาชื่อเกมฟรี", placeholder="เช่น Steam, Epic, itch.io...")
    only_active = st.sidebar.checkbox("แสดงเฉพาะรายการที่ยัง Active", value=True)

    all_platforms = sorted(
        {
            p.strip()
            for g in giveaways
            for p in str(g.get("platforms", "")).split(",")
            if p.strip()
        }
    )
    selected_platforms = st.sidebar.multiselect(
        "กรองตามแพลตฟอร์ม",
        options=all_platforms,
        default=[],
    )

    render_sidebar_footer()

    # Filter list
    filtered = []
    q_lower = search_q.strip().lower()
    for item in giveaways:
        if only_active and str(item.get("status", "")).lower() != "active":
            continue
        title = str(item.get("title", ""))
        desc = str(item.get("description", ""))
        plats = str(item.get("platforms", ""))
        if q_lower and q_lower not in title.lower() and q_lower not in desc.lower():
            continue
        if selected_platforms and not any(p in plats for p in selected_platforms):
            continue
        filtered.append(item)

    # KPIs
    total_worth_usd = sum(parse_worth_usd(g.get("worth_usd")) for g in filtered)
    total_claimed = sum(safe_int(g.get("users_claimed")) for g in filtered)

    k1, k2, k3 = st.columns(3)
    k1.metric("จำนวนเกมแจกฟรีที่พบ", f"{len(filtered)} เกม")
    k2.metric(
        "มูลค่ารวมทั้งหมด",
        f"฿{total_worth_usd * thb_rate:,.0f}",
        delta=f"${total_worth_usd:,.2f} USD",
    )
    k3.metric("จำนวนผู้กดรับสะสม", f"{total_claimed:,} คน")

    st.divider()

    if not giveaways:
        st.warning("ยังไม่มีข้อมูลเกมแจกฟรีใน MongoDB — กรุณารัน Make.com Scenario 1 ก่อน")
        return

    if not filtered:
        st.info("ไม่พบเกมแจกฟรีที่ตรงกับเงื่อนไขการค้นหา")
        return

    grid = st.columns(3)
    for idx, item in enumerate(filtered):
        with grid[idx % 3]:
            with st.container(border=True):
                img = item.get("thumbnail") or item.get("image")
                if img:
                    st.image(img, width="stretch")

                st.markdown(f"**{item.get('title', 'Unknown Giveaway')}**")

                worth_str = item.get("worth_usd") or "N/A"
                worth_val = parse_worth_usd(worth_str)
                worth_thb_label = f" (~฿{worth_val * thb_rate:,.0f})" if worth_val > 0 else ""
                st.caption(f"💎 มูลค่าปกติ: **{worth_str}**{worth_thb_label}")
                st.caption(f"🖥️ แพลตฟอร์ม: {item.get('platforms', 'PC')}")
                st.caption(
                    f"⏳ หมดเขต: `{item.get('end_date', 'N/A')}`  |  👥 กดรับแล้ว {safe_int(item.get('users_claimed')):,}"
                )

                desc = str(item.get("description", "")).strip()
                if desc:
                    short_desc = desc[:120] + "..." if len(desc) > 120 else desc
                    st.write(short_desc)

                claim_url = item.get("claim_url") or item.get("open_giveaway_url")
                if claim_url:
                    st.link_button("🎁 กดรับเกมฟรี", claim_url, width="stretch")


if __name__ == "__main__":
    main()
