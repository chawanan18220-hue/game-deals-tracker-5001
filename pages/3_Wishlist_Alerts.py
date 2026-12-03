"""Page 3: Wishlist Alerts (Snowflake SQL CRUD + 4-Table JOIN) & Make.com Live Control."""

import time

import pandas as pd
import streamlit as st

from utils.db_sql import (
    add_wishlist_alert,
    create_user,
    delete_wishlist_alert,
    is_sql_configured,
    toggle_wishlist_alert,
)
from utils.make_webhook import is_webhook_configured, trigger_make_webhook
from utils.ui_helpers import (
    clear_all_caches,
    load_alert_history,
    load_fx_rate,
    load_users,
    load_wishlist_alerts,
    render_sidebar_footer,
    safe_float,
)

st.set_page_config(
    page_title="Wishlist Alerts & Automation",
    page_icon="⭐",
    layout="wide",
)


def main() -> None:
    st.title("⭐ Wishlist Price Alerts & Make.com Control")
    st.caption(
        "จัดการผู้ใช้และเงื่อนไขติดตามราคาบน **Snowflake (SQL)** พร้อมสั่งงาน **Make.com Scenario 2** ส่งแจ้งเตือนเข้า Telegram สดๆ"
    )

    render_sidebar_footer()

    fx = load_fx_rate()
    thb_rate = safe_float(fx.get("usd_to_thb"), 34.5)

    # --- Section A: Make.com Live Automation Control ---
    st.subheader("⚡ แผงควบคุม Make.com Automation (Scenario 2: Webhook & Telegram)")
    if not is_webhook_configured():
        st.warning("ยังไม่ได้ตั้งค่า `MAKE_WEBHOOK_URL` ใน `.env`")

    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("🔔 เช็ค Wishlist & แจ้งเตือน Telegram ตอนนี้", type="primary", width="stretch"):
            with st.spinner("กำลังสั่ง Make.com ตรวจ Wishlist จาก Snowflake และเช็คราคาล่าสุด..."):
                ok, msg = trigger_make_webhook("check_wishlist")
            if ok:
                st.success(msg)
                time.sleep(8)
                clear_all_caches()
                st.rerun()
            else:
                st.error(msg)

    with b2:
        if st.button("📨 ส่งสรุป Top 5 ดีลวันนี้เข้า Telegram", width="stretch"):
            with st.spinner("กำลังดึง Top 5 ดีลจาก MongoDB ส่งเข้า Telegram..."):
                ok, msg = trigger_make_webhook("send_digest")
            if ok:
                st.success(msg)
            else:
                st.error(msg)

    with b3:
        if st.button("🩺 ทดสอบเชื่อมต่อ Make.com (Ping)", width="stretch"):
            with st.spinner("กำลังส่ง Ping ไปยัง Make.com Webhook..."):
                ok, msg = trigger_make_webhook("ping")
            if ok:
                st.toast(msg, icon="✅")
                st.success(msg)
            else:
                st.error(msg)

    st.divider()

    if not is_sql_configured():
        st.error("ยังไม่ได้ตั้งค่า Snowflake ใน `.env` ไม่สามารถจัดการ Wishlist ได้")
        return

    # --- Section B: Add User & Wishlist Alert on Snowflake ---
    users = load_users()
    col_form, col_list = st.columns([1, 1.6])

    with col_form:
        st.subheader("➕ เพิ่มเกมติดตามราคา (Snowflake)")
        if not users:
            st.info("ยังไม่มีผู้ใช้งานในตาราง `USERS` กรุณาเพิ่มผู้ใช้งานด้านล่างก่อนครับ")
        else:
            user_map = {f"{u['username']} ({u['email']})": int(u["user_id"]) for u in users}
            with st.form("add_wishlist_form", clear_on_submit=True):
                selected_user_label = st.selectbox("ผู้รับแจ้งเตือน (Snowflake USERS)", options=list(user_map.keys()))
                game_keyword = st.text_input(
                    "ชื่อเกม / คำค้นหา (Keyword)",
                    placeholder="เช่น Batman, Elden Ring, Cyberpunk",
                )
                target_price_usd = st.number_input(
                    "ราคาเป้าหมายสูงสุด (USD)",
                    min_value=0.0,
                    max_value=200.0,
                    value=10.0,
                    step=0.5,
                )
                st.caption(f"เทียบเท่าประมาณ **฿{target_price_usd * thb_rate:,.0f} บาท** (เรท ฿{thb_rate:.2f}/USD)")
                submitted = st.form_submit_button("บันทึกลง Snowflake WISHLIST_ALERTS", type="primary", width="stretch")

                if submitted:
                    if not game_keyword.strip():
                        st.warning("กรุณากรอกชื่อเกมที่ต้องการติดตาม")
                    else:
                        try:
                            new_id = add_wishlist_alert(
                                user_map[selected_user_label],
                                game_keyword,
                                target_price_usd,
                            )
                            clear_all_caches()
                            st.success(f"เพิ่มรายการติดตาม #{new_id} ลง Snowflake เรียบร้อยแล้ว!")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"เกิดข้อผิดพลาด: {exc}")

        with st.expander("👤 เพิ่มผู้ใช้งานใหม่ (Snowflake USERS)"):
            with st.form("add_user_form", clear_on_submit=True):
                new_username = st.text_input("ชื่อผู้ใช้ (Username)", placeholder="เช่น Somchai")
                new_email = st.text_input("อีเมล (Email)", placeholder="somchai@example.com")
                add_u_btn = st.form_submit_button("บันทึกผู้ใช้", width="stretch")
                if add_u_btn:
                    if not new_username.strip() or not new_email.strip():
                        st.warning("กรุณากรอกทั้ง Username และ Email")
                    else:
                        try:
                            uid = create_user(new_username, new_email)
                            clear_all_caches()
                            st.success(f"บันทึกผู้ใช้ #{uid} สำเร็จ!")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"บันทึกผู้ใช้ไม่สำเร็จ: {exc}")

    with col_list:
        st.subheader("📋 รายการ Wishlist ที่กำลังติดตาม (`WISHLIST_ALERTS`)")
        alerts = load_wishlist_alerts()
        if not alerts:
            st.info("ยังไม่มีรายการ Wishlist ใน Snowflake")
        else:
            for item in alerts:
                aid = int(item["alert_id"])
                is_active = bool(item.get("active"))
                target_usd = safe_float(item.get("target_price_usd"))
                matched_usd = item.get("last_matched_price_usd")
                matched_text = (
                    f"${safe_float(matched_usd):.2f} (~฿{safe_float(matched_usd) * thb_rate:,.0f})"
                    if matched_usd is not None
                    else "ยังไม่เคยแจ้งเตือน"
                )
                status_badge = "🟢 Active" if is_active else "⚪ Paused"

                with st.container(border=True):
                    r1, r2, r3 = st.columns([2.2, 0.9, 0.7])
                    with r1:
                        st.markdown(f"**#{aid} {item['game_keyword']}** — {status_badge}")
                        st.caption(
                            f"👤 {item['username']} | 🎯 เป้า: <= ${target_usd:.2f} (~฿{target_usd * thb_rate:,.0f}) | 🏷️ ล่าสุด: {matched_text}"
                        )
                        if item.get("last_notified_at"):
                            st.caption(f"🕒 แจ้งเตือนล่าสุด: {item['last_notified_at']}")
                    with r2:
                        toggle_label = "พักชั่วคราว" if is_active else "เปิดใช้งาน"
                        if st.button(toggle_label, key=f"tgl_{aid}", width="stretch"):
                            toggle_wishlist_alert(aid, not is_active)
                            clear_all_caches()
                            st.rerun()
                    with r3:
                        if st.button("🗑️ ลบ", key=f"del_{aid}", width="stretch"):
                            delete_wishlist_alert(aid)
                            clear_all_caches()
                            st.rerun()

    st.divider()

    # --- Section C: Notification History (4-Table SQL JOIN) ---
    st.subheader("📜 ประวัติการแจ้งเตือนจริง (`ALERT_HISTORY` JOIN 4 ตารางบน Snowflake)")
    history = load_alert_history(limit=50)
    if not history:
        st.info("ยังไม่มีประวัติแจ้งเตือนใน `ALERT_HISTORY` — ลองกดปุ่ม 'เช็ค Wishlist & แจ้งเตือน Telegram ตอนนี้' ด้านบนครับ")
    else:
        hist_df = pd.DataFrame(history)
        hist_df["matched_price_usd"] = hist_df["matched_price_usd"].apply(safe_float)
        hist_df["price_thb"] = (hist_df["matched_price_usd"] * thb_rate).round(0)

        display_cols = [
            "log_id",
            "username",
            "game_keyword",
            "matched_title",
            "store_name",
            "matched_price_usd",
            "price_thb",
            "deal_url",
            "sent_at",
        ]
        st.dataframe(
            hist_df[display_cols],
            width="stretch",
            hide_index=True,
            column_config={
                "log_id": st.column_config.NumberColumn("ID", width="small"),
                "username": "ผู้ใช้",
                "game_keyword": "คำค้น Wishlist",
                "matched_title": "ชื่อเกมที่เจอ",
                "store_name": "ร้านค้า (STORES)",
                "matched_price_usd": st.column_config.NumberColumn("ราคา (USD)", format="$%.2f"),
                "price_thb": st.column_config.NumberColumn("ราคา (บาท)", format="฿%,.0f"),
                "deal_url": st.column_config.LinkColumn("ลิงก์ดีล", display_text="เปิดดีล"),
                "sent_at": "เวลาที่ส่ง",
            },
        )

    with st.expander("🔍 ดูคำสั่ง SQL 4-Table JOIN ที่ใช้ดึงประวัติแจ้งเตือน"):
        st.code(
            """SELECT h.LOG_ID, u.USERNAME, u.EMAIL, w.GAME_KEYWORD,
       h.MATCHED_TITLE, COALESCE(s.STORE_NAME, h.STORE_ID) AS STORE_NAME,
       h.MATCHED_PRICE_USD, h.DEAL_URL, h.SENT_AT
FROM ALERT_HISTORY h
JOIN WISHLIST_ALERTS w ON h.ALERT_ID = w.ALERT_ID
JOIN USERS u ON w.USER_ID = u.USER_ID
LEFT JOIN STORES s ON h.STORE_ID = s.STORE_ID
ORDER BY h.SENT_AT DESC;""",
            language="sql",
        )


if __name__ == "__main__":
    main()
