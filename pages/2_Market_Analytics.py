"""Page 2: Market Analytics (MongoDB Deals + Price History + Snowflake Stores/FX)."""

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.stores import get_store_name
from utils.ui_helpers import (
    load_automation_logs,
    load_deals,
    load_fx_rate,
    load_store_map,
    render_sidebar_footer,
    safe_float,
    safe_int,
)

st.set_page_config(
    page_title="Market Analytics",
    page_icon="📊",
    layout="wide",
)


def main() -> None:
    st.title("📊 Market Analytics & Price History")
    st.caption(
        "วิเคราะห์ความคุ้มค่าของดีลเกมโดยผสานข้อมูล MongoDB (`deals` + Nested Array `price_history[]`) กับ Snowflake (`STORES` & `FX_RATES`)"
    )

    render_sidebar_footer()

    deals = load_deals(limit=100)
    if not deals:
        st.warning("ยังไม่มีข้อมูลดีลใน MongoDB สำหรับสร้างกราฟ")
        return

    fx = load_fx_rate()
    thb_rate = safe_float(fx.get("usd_to_thb"), 34.5)
    store_map = load_store_map()

    rows = []
    for d in deals:
        sale_usd = safe_float(d.get("sale_price_usd"))
        normal_usd = safe_float(d.get("normal_price_usd"))
        history = d.get("price_history") or []
        rows.append(
            {
                "title": d.get("title", "Unknown"),
                "store_name": get_store_name(d.get("store_id", ""), store_map),
                "sale_price_usd": sale_usd,
                "sale_price_thb": round(sale_usd * thb_rate, 2),
                "normal_price_usd": normal_usd,
                "savings_pct": round(safe_float(d.get("savings_pct")), 2),
                "deal_rating": safe_float(d.get("deal_rating")),
                "steam_rating_percent": safe_int(d.get("steam_rating_percent")),
                "metacritic_score": safe_int(d.get("metacritic_score")),
                "history_days": len(history),
                "price_history": history,
            }
        )

    df = pd.DataFrame(rows)

    # Top summary metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("จำนวนร้านค้าที่มีดีล", f"{df['store_name'].nunique()} ร้าน")
    m2.metric("ส่วนลดเฉลี่ยทั้งหมด", f"{df['savings_pct'].mean():.1f}%")
    m3.metric("ราคาขายเฉลี่ย (บาท)", f"฿{df['sale_price_thb'].mean():,.0f}")
    m4.metric("คะแนน Steam เฉลี่ย", f"{df['steam_rating_percent'].mean():.0f}%")

    st.divider()

    # --- Chart 1 & Chart 2 ---
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("1. จำนวนดีลและส่วนลดเฉลี่ยแยกตามร้านค้า")
        store_summary = (
            df.groupby("store_name", as_index=False)
            .agg(
                deal_count=("title", "count"),
                avg_savings=("savings_pct", "mean"),
                avg_price_thb=("sale_price_thb", "mean"),
            )
            .sort_values("deal_count", ascending=False)
        )
        store_summary["avg_savings"] = store_summary["avg_savings"].round(1)
        store_summary["avg_price_thb"] = store_summary["avg_price_thb"].round(0)

        fig_bar = px.bar(
            store_summary,
            x="store_name",
            y="deal_count",
            color="avg_savings",
            text="deal_count",
            color_continuous_scale="Tealgrn",
            labels={
                "store_name": "ร้านค้า (Snowflake STORES)",
                "deal_count": "จำนวนดีล",
                "avg_savings": "ส่วนลดเฉลี่ย (%)",
            },
            hover_data={"avg_price_thb": True, "avg_savings": True},
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(height=420, margin=dict(t=20, b=20))
        st.plotly_chart(fig_bar, width="stretch")

    with c2:
        st.subheader("2. แผนภาพความคุ้มค่า (ราคาบาท vs คะแนน Steam)")
        fig_scatter = px.scatter(
            df,
            x="sale_price_thb",
            y="steam_rating_percent",
            size="savings_pct",
            color="store_name",
            hover_name="title",
            hover_data={
                "sale_price_usd": ":.2f",
                "savings_pct": ":.1f",
                "deal_rating": ":.1f",
                "metacritic_score": True,
                "store_name": False,
            },
            labels={
                "sale_price_thb": "ราคาขาย (บาท)",
                "steam_rating_percent": "คะแนนรีวิว Steam (%)",
                "store_name": "ร้านค้า",
                "savings_pct": "ส่วนลด (%)",
            },
        )
        fig_scatter.update_layout(height=420, margin=dict(t=20, b=20))
        st.plotly_chart(fig_scatter, width="stretch")
        st.caption("💡 ยิ่งอยู่ **มุมซ้ายบน** = เกมรีวิวสูงแต่ราคาถูกมาก")

    st.divider()

    # --- Chart 3: Price History from MongoDB Nested Array ---
    st.subheader("3. แนวโน้มราคาย้อนหลังรายวัน (MongoDB Nested Array `price_history[]`)")

    sorted_deals_for_hist = sorted(
        rows, key=lambda r: (r["history_days"], r["deal_rating"]), reverse=True
    )
    game_labels = [
        f"{r['title']} [{r['store_name']}] — เก็บประวัติแล้ว {r['history_days']} วัน"
        for r in sorted_deals_for_hist
    ]
    selected_idx = st.selectbox(
        "เลือกเกมเพื่อดูประวัติราคาที่ Make.com สะสมไว้",
        options=range(len(game_labels)),
        format_func=lambda i: game_labels[i],
    )

    chosen = sorted_deals_for_hist[selected_idx]
    hist_list = chosen["price_history"]
    if not hist_list:
        st.info("เกมนี้ยังไม่มีข้อมูลใน `price_history[]`")
    else:
        hist_df = pd.DataFrame(hist_list)
        hist_df["price_usd"] = hist_df["price_usd"].apply(safe_float)
        hist_df["price_thb"] = (hist_df["price_usd"] * thb_rate).round(2)
        hist_df["savings_pct"] = hist_df["savings_pct"].apply(safe_float).round(1)
        hist_df = hist_df.sort_values("date")

        fig_line = px.line(
            hist_df,
            x="date",
            y="price_thb",
            markers=True,
            hover_data={"price_usd": ":.2f", "savings_pct": ":.1f"},
            labels={"date": "วันที่บันทึก", "price_thb": "ราคาขาย (บาท)"},
            title=f"ประวัติราคา: {chosen['title']} ({chosen['store_name']})",
        )
        fig_line.update_traces(line=dict(width=3), marker=dict(size=10))
        fig_line.update_layout(height=360, xaxis_type="category")
        st.plotly_chart(fig_line, width="stretch")

        with st.expander("ดูโครงสร้าง Document `price_history[]` ดิบจาก MongoDB"):
            st.json({"title": chosen["title"], "price_history": hist_list})

    # --- Section 4: Automation Logs ---
    st.divider()
    st.subheader("4. ประวัติการ Sync ข้อมูลอัตโนมัติ (Make.com → MongoDB `automation_logs`)")
    logs = load_automation_logs(limit=20)
    if logs:
        st.dataframe(pd.DataFrame(logs), width="stretch", hide_index=True)
    else:
        st.info("ยังไม่มีประวัติใน `automation_logs`")


if __name__ == "__main__":
    main()
