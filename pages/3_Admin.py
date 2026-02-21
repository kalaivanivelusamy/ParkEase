import streamlit as st
from datetime import datetime, timedelta
import config
from utils import init_session, get_settings, get_vehicles, vehicles_df

st.set_page_config(page_title="Admin — ParkEase", page_icon="⚙️", layout="wide")
init_session()

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Mono:wght@500&family=DM+Sans:wght@400;500&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .page-title  { font-family:'Syne',sans-serif; font-size:1.8rem; font-weight:800; color:#f0b429; }
  .page-sub    { color:#6b6b8a; font-size:0.85rem; margin-top:2px; margin-bottom:20px; }
  .panel       { background:#13131a; border:1px solid #2a2a3a; border-radius:14px; padding:20px; margin-bottom:16px; }
  .panel h3    { font-family:'Syne',sans-serif; font-size:1rem; font-weight:700; color:#e8e8f0; margin-bottom:4px; }
  .signup-card { background:#1c1c28; border:1px solid #2a2a3a; border-radius:10px;
                 padding:14px 16px; margin-bottom:8px; }
  .signup-name { font-weight:600; color:#e8e8f0; font-size:0.9rem; }
  .signup-meta { font-size:0.76rem; color:#6b6b8a; margin-top:3px; line-height:1.6; }
  .status-on   { background:rgba(74,222,128,0.12); color:#4ade80; border:1px solid rgba(74,222,128,0.3);
                 border-radius:20px; padding:3px 12px; font-size:0.75rem; display:inline-block; }
  .status-off  { background:rgba(248,113,113,0.12); color:#f87171; border:1px solid rgba(248,113,113,0.3);
                 border-radius:20px; padding:3px 12px; font-size:0.75rem; display:inline-block; }
  .stButton > button  { border-radius:8px !important; font-weight:600 !important; }
  .stTextInput > div > div > input { background:#13131a !important; border:1px solid #2a2a3a !important;
                                      color:#e8e8f0 !important; border-radius:8px !important; }
</style>
""", unsafe_allow_html=True)

# ── PASSWORD GATE ─────────────────────────────────────────
if not st.session_state.admin_auth:
    st.markdown('<div class="page-title">⚙️ Admin Panel</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Password protected. ParkEase administrators only.</div>', unsafe_allow_html=True)

    with st.form("admin_login"):
        pwd = st.text_input("Password", type="password", placeholder="Enter admin password")
        login = st.form_submit_button("Unlock Admin", use_container_width=True, type="primary")
        if login:
            if pwd == config.ADMIN_PASSWORD:
                st.session_state.admin_auth = True
                st.rerun()
            else:
                st.error("Incorrect password")
    st.stop()

# ── AUTHENTICATED ─────────────────────────────────────────
st.markdown('<div class="page-title">⚙️ Admin Panel</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Authenticated · {datetime.now().strftime("%A, %d %B %Y %I:%M %p")}</div>', unsafe_allow_html=True)

if st.button("🔒 Logout"):
    st.session_state.admin_auth = False
    st.rerun()

s = get_settings()

# ════════════════════════════════════════════════════
# TABS
# ════════════════════════════════════════════════════
tab1, tab2, tab3 = st.tabs(["🎛️ Demo Control", "📝 Trial Signups", "⚙️ Shed Settings"])

# ── TAB 1: DEMO CONTROL ───────────────────────────────────
with tab1:
    st.markdown("### Demo Access Control")
    st.markdown("Enable or disable the Demo POC and Dashboard pages. Use this to manage trial periods.")
    st.markdown("")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**🟢 Demo Status**")

        demo_on = st.toggle(
            "Demo POC & Dashboard Enabled",
            value=s.get("demo_enabled", True),
            key="demo_toggle",
            help="Toggle off to immediately disable all demo pages"
        )

        expiry_str = s.get("demo_expiry", "2026-03-01")
        try:
            expiry_dt = datetime.strptime(expiry_str, "%Y-%m-%d").date()
        except Exception:
            expiry_dt = datetime.now().date() + timedelta(days=7)

        expiry_date = st.date_input(
            "Trial Expiry Date",
            value=expiry_dt,
            min_value=datetime.now().date(),
            help="Demo auto-disables after this date"
        )

        days_left = (expiry_date - datetime.now().date()).days
        if demo_on and days_left >= 0:
            st.markdown(f'<span class="status-on">✅ LIVE — {days_left} day(s) remaining</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-off">⛔ DISABLED</span>', unsafe_allow_html=True)

        st.markdown("")
        if st.button("💾 Save Demo Settings", use_container_width=True, type="primary"):
            s["demo_enabled"] = demo_on
            s["demo_expiry"]  = expiry_date.strftime("%Y-%m-%d")
            st.session_state.settings = s
            st.success(f"✅ Saved! Demo {'enabled' if demo_on else 'disabled'} until {expiry_date}")

        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**⚡ Quick Trial Extensions**")
        st.markdown('<p style="font-size:0.8rem;color:#6b6b8a;">One-click extensions from today</p>', unsafe_allow_html=True)

        ec1, ec2 = st.columns(2)
        with ec1:
            if st.button("+ 3 Days", use_container_width=True):
                new_exp = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
                s["demo_expiry"] = new_exp
                s["demo_enabled"] = True
                st.session_state.settings = s
                st.success(f"Extended to {new_exp}")
                st.rerun()
            if st.button("+ 14 Days", use_container_width=True):
                new_exp = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
                s["demo_expiry"] = new_exp
                s["demo_enabled"] = True
                st.session_state.settings = s
                st.success(f"Extended to {new_exp}")
                st.rerun()
        with ec2:
            if st.button("+ 7 Days", use_container_width=True):
                new_exp = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                s["demo_expiry"] = new_exp
                s["demo_enabled"] = True
                st.session_state.settings = s
                st.success(f"Extended to {new_exp}")
                st.rerun()
            if st.button("⛔ Disable Now", use_container_width=True):
                s["demo_enabled"] = False
                st.session_state.settings = s
                st.warning("Demo disabled immediately.")
                st.rerun()

        st.markdown("")
        st.markdown(f"""
        <div style="font-size:0.78rem; color:#6b6b8a; line-height:1.8; background:#0a0a0f;
                    border-radius:8px; padding:10px 12px;">
          📌 <strong style="color:#e8e8f0;">Current expiry:</strong> {s.get('demo_expiry','—')}<br>
          📌 <strong style="color:#e8e8f0;">Status:</strong> {'Enabled' if s.get('demo_enabled') else 'Disabled'}<br>
          📌 <strong style="color:#e8e8f0;">Days left:</strong> {days_left}
        </div>""", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Deployment note
    st.info("💡 **Note:** Changes here affect the live session only. To make permanent changes across restarts, update `config.py` in your repo and redeploy on Streamlit Cloud.")

# ── TAB 2: TRIAL SIGNUPS ──────────────────────────────────
with tab2:
    signups = st.session_state.get("signups", [])
    st.markdown(f"### Trial Signups — {len(signups)} total")

    if not signups:
        st.info("No signups yet. Share the landing page to start collecting leads.")
    else:
        import urllib.parse
        for i, sg in enumerate(reversed(signups)):
            msg = (f"Hi {sg['name']}! Your ParkEase trial for {sg['shed']} is ready.\n"
                   f"Try it here: https://parkease.streamlit.app\n"
                   f"Valid for 7 days. Reply if you need help!")
            wa_url = f"https://wa.me/91{sg['phone']}?text={urllib.parse.quote(msg)}"

            st.markdown(f"""
            <div class="signup-card">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;">
                <div>
                  <div class="signup-name">🏪 {sg['shed']}</div>
                  <div class="signup-meta">
                    👤 {sg['name']} · 📱 {sg['phone']}<br>
                    🅿️ {sg['slots']} slots · 📍 {sg.get('location','—')}<br>
                    🕐 {sg.get('time','—')}
                  </div>
                </div>
                <a href="{wa_url}" target="_blank">
                  <button style="background:#25d366;color:#000;border:none;border-radius:8px;
                                 padding:8px 14px;font-size:0.78rem;font-weight:700;cursor:pointer;">
                    💬 WhatsApp
                  </button>
                </a>
              </div>
            </div>""", unsafe_allow_html=True)

        # Export signups
        import pandas as pd
        df_sg = pd.DataFrame(signups)
        csv_sg = df_sg.to_csv(index=False)
        st.download_button("⬇ Export Signups CSV", data=csv_sg,
                           file_name="parkease_signups.csv", mime="text/csv")

# ── TAB 3: SHED SETTINGS ─────────────────────────────────
with tab3:
    st.markdown("### Shed & Pricing Settings")
    st.markdown("Changes apply immediately to the live session.")
    st.markdown("")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🏪 Shed Info**")
        shed_name = st.text_input("Shed Name", value=s["shed_name"])
        wa_number = st.text_input("WhatsApp Number (with country code)", value=s["wa_number"],
                                   help="e.g. 919538968245 for +91 95389 68245")
        capacity  = st.number_input("Total Parking Slots", min_value=1, value=s["capacity"])

    with col2:
        st.markdown("**💰 Pricing**")
        rate_mode = st.radio("Rate Mode", ["day", "hour"],
                             index=0 if s["rate_mode"] == "day" else 1,
                             format_func=lambda x: "Per Day (Flat)" if x == "day" else "Per Hour",
                             horizontal=True)
        rate      = st.number_input(
            f"Rate (₹ per {'day' if rate_mode=='day' else 'hour'})",
            min_value=1, value=s["rate"]
        )
        grace     = st.number_input("Grace Period (minutes)", min_value=0, value=s["grace"])
        overnight = st.number_input("Overnight Extra Charge (₹)", min_value=0, value=s["overnight"],
                                     disabled=(rate_mode != "day"))
        alert_hrs = st.number_input("Long Stay Alert (hours)", min_value=1, value=s["alert_hrs"])

    st.markdown("")
    if st.button("💾 Save All Settings", type="primary", use_container_width=True):
        s.update({
            "shed_name":  shed_name,
            "wa_number":  wa_number,
            "capacity":   capacity,
            "rate_mode":  rate_mode,
            "rate":       rate,
            "grace":      grace,
            "overnight":  overnight,
            "alert_hrs":  alert_hrs,
        })
        st.session_state.settings = s
        st.success("✅ All settings saved!")

    # Live stats summary
    st.markdown("---")
    st.markdown("### 📊 Session Stats")
    vehicles = get_vehicles()
    c1,c2,c3 = st.columns(3)
    with c1:
        st.metric("Total Entries", len(vehicles))
    with c2:
        st.metric("Revenue Collected", f"₹{st.session_state.today_revenue}")
    with c3:
        st.metric("Currently Parked", len([v for v in vehicles if v["status"]=="parked"]))
