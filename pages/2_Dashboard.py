import streamlit as st
from datetime import datetime
import pandas as pd
import config
from utils import (init_session, get_settings, demo_guard, get_vehicles,
                   vehicles_df, get_fee_for, fmt_duration,
                   add_vehicle, checkout_vehicle)

st.set_page_config(page_title="Dashboard — ParkEase", page_icon="📊", layout="wide")
init_session()
demo_guard()
s = get_settings()

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Mono:wght@500&family=DM+Sans:wght@400;500&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .page-title  { font-family:'Syne',sans-serif; font-size:1.8rem; font-weight:800; color:#f0b429; }
  .page-sub    { color:#6b6b8a; font-size:0.85rem; margin-top:2px; margin-bottom:16px; }
  .stat-card   { background:#13131a; border:1px solid #2a2a3a; border-radius:14px; padding:18px; }
  .stat-label  { font-size:0.67rem; text-transform:uppercase; letter-spacing:1.5px;
                 color:#6b6b8a; font-family:'DM Mono',monospace; margin-bottom:8px; }
  .stat-value  { font-family:'Syne',sans-serif; font-size:2rem; font-weight:800; line-height:1; }
  .stat-sub    { font-size:0.72rem; color:#6b6b8a; margin-top:4px; }
  .alert-row   { background:#1c0a0a; border-left:3px solid #f87171; }
  .panel       { background:#13131a; border:1px solid #2a2a3a; border-radius:14px; padding:18px; }
  .mono        { font-family:'DM Mono',monospace; letter-spacing:2px; }
  .pill-parked { background:rgba(96,165,250,0.12); color:#60a5fa;
                 border:1px solid rgba(96,165,250,0.25); border-radius:20px;
                 padding:2px 10px; font-size:0.7rem; }
  .pill-paid   { background:rgba(74,222,128,0.12); color:#4ade80;
                 border:1px solid rgba(74,222,128,0.25); border-radius:20px;
                 padding:2px 10px; font-size:0.7rem; }
  .pill-alert  { background:rgba(248,113,113,0.12); color:#f87171;
                 border:1px solid rgba(248,113,113,0.25); border-radius:20px;
                 padding:2px 10px; font-size:0.7rem; }
  .stButton > button { border-radius:8px !important; font-weight:600 !important; }
</style>
""", unsafe_allow_html=True)

now = datetime.now()
st.markdown('<div class="page-title">📊 Shed Dashboard</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">{s["shed_name"]} · {now.strftime("%A, %d %B %Y · %I:%M %p")}</div>', unsafe_allow_html=True)

# ── TOP ACTIONS ───────────────────────────────────────────
col_r, col_s = st.columns([6,1])
with col_r:
    if st.button("🔄 Refresh", help="Refresh live data"):
        st.rerun()
with col_s:
    if st.button("+ Simulate Entry"):
        import random
        samples = [("TN 45 CD 5678","Murugan R"),("KA 01 MN 9988","Suresh P"),
                   ("TN 22 EF 3344","Anitha K"),("TN 73 GH 7711","Balu S"),
                   ("PY 01 AB 1122","Priya M"),("TN 09 ZZ 4455","Karthik V")]
        idx = len(get_vehicles()) % len(samples)
        v, o = samples[idx]
        rec = add_vehicle(v, o, method="QR")
        st.success(f"✅ {v} added · Slot {rec['slot']}")
        st.rerun()

# ── STATS ─────────────────────────────────────────────────
vehicles  = get_vehicles()
parked    = [v for v in vehicles if v["status"] == "parked"]
paid      = [v for v in vehicles if v["status"] == "paid"]
alerts    = [v for v in parked if (now - v["entry_time"]).total_seconds()/3600 > s["alert_hrs"]]
revenue   = st.session_state.today_revenue
capacity  = s["capacity"]
pct_full  = round(len(parked)/capacity*100) if capacity else 0

c1,c2,c3,c4 = st.columns(4)
cards = [
    (c1, "Currently Parked", str(len(parked)), f"of {capacity} slots · {pct_full}% full", "#60a5fa"),
    (c2, "Today's Revenue",  f"₹{revenue}",    f"{len(paid)} paid exits", "#4ade80"),
    (c3, "Total Entries",    str(len(vehicles)), "vehicles today", "#f0b429"),
    (c4, "Alerts",           str(len(alerts)),  f"vehicles >{s['alert_hrs']}hrs", "#f87171"),
]
for col, label, val, sub, color in cards:
    with col:
        st.markdown(f"""
        <div class="stat-card">
          <div class="stat-label">{label}</div>
          <div class="stat-value" style="color:{color}">{val}</div>
          <div class="stat-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("")

# ── ALERTS BANNER ─────────────────────────────────────────
if alerts:
    st.warning(f"⚠️ **{len(alerts)} vehicle(s)** have been parked for more than {s['alert_hrs']} hours: " +
               ", ".join(v["vehicle"] for v in alerts))

# ── REVENUE BREAKDOWN + HEADCOUNT ─────────────────────────
bc1, bc2, bc3 = st.columns(3)
with bc1:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("**💰 Revenue Breakdown**")
    dig = st.session_state.today_digital
    csh = st.session_state.today_cash
    st.markdown(f"""
    <div style="font-size:0.85rem; line-height:2; margin-top:8px;">
      <div style="display:flex;justify-content:space-between;">
        <span style="color:#6b6b8a;">Digital (UPI/Card)</span>
        <span style="font-family:'DM Mono',monospace;">₹{dig}</span>
      </div>
      <div style="display:flex;justify-content:space-between;">
        <span style="color:#6b6b8a;">Cash</span>
        <span style="font-family:'DM Mono',monospace;">₹{csh}</span>
      </div>
      <div style="display:flex;justify-content:space-between; border-top:1px solid #2a2a3a; padding-top:8px; margin-top:4px;">
        <span style="color:#e8e8f0; font-weight:600;">Total</span>
        <span style="font-family:'DM Mono',monospace; color:#f0b429; font-weight:700;">₹{revenue}</span>
      </div>
    </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with bc2:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("**📋 Pricing Settings**")
    rate_str = f"₹{s['rate']}/{'day' if s['rate_mode']=='day' else 'hr'}"
    st.markdown(f"""
    <div style="font-size:0.85rem; line-height:2; margin-top:8px;">
      <div style="display:flex;justify-content:space-between;">
        <span style="color:#6b6b8a;">Rate Mode</span>
        <span>{'Per Day' if s['rate_mode']=='day' else 'Per Hour'}</span>
      </div>
      <div style="display:flex;justify-content:space-between;">
        <span style="color:#6b6b8a;">Rate</span>
        <span style="font-family:'DM Mono',monospace; color:#f0b429;">{rate_str}</span>
      </div>
      <div style="display:flex;justify-content:space-between;">
        <span style="color:#6b6b8a;">Grace Period</span>
        <span>{s['grace']} min</span>
      </div>
      <div style="display:flex;justify-content:space-between;">
        <span style="color:#6b6b8a;">Alert Threshold</span>
        <span>{s['alert_hrs']} hrs</span>
      </div>
    </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with bc3:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("**🧮 Headcount Check**")
    st.markdown('<p style="font-size:0.78rem;color:#6b6b8a;margin-bottom:8px;">Enter physical count to detect unregistered vehicles.</p>', unsafe_allow_html=True)
    physical = st.number_input("Physical count", min_value=0, value=len(parked), key="hc_dash", label_visibility="collapsed")
    gap = physical - len(parked)
    if gap > 0:
        st.error(f"⚠️ {gap} vehicle(s) parked without check-in!")
    elif gap < 0:
        st.warning(f"ℹ️ {abs(gap)} more in system than physical")
    else:
        st.success("✅ Count matches — all good!")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("---")

# ── MANUAL ENTRY ──────────────────────────────────────────
with st.expander("➕ Manual Entry Override", expanded=False):
    st.markdown("For vehicles without the app or WhatsApp")
    mc1, mc2, mc3 = st.columns([2,2,1])
    with mc1:
        me_v = st.text_input("Vehicle Number", placeholder="TN 39 AB 5678", key="me_v_dash").upper()
    with mc2:
        me_o = st.text_input("Owner Name", placeholder="Owner name", key="me_o_dash")
    with mc3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("+ Add Entry", use_container_width=True):
            if me_v:
                rec = add_vehicle(me_v, me_o or "Unknown", method="Manual")
                st.success(f"Added {me_v} · Slot {rec['slot']}")
                st.rerun()
            else:
                st.error("Enter vehicle number")

# ── FILTER + TABLE ────────────────────────────────────────
st.markdown("### Live Parking Log")
filter_col, search_col = st.columns([3,2])
with filter_col:
    filt = st.radio("Filter", ["All", "Parked", "Exited", "Alerts"], horizontal=True, key="dash_filt")
with search_col:
    search = st.text_input("Search vehicle / owner", placeholder="TN 39...", key="dash_search", label_visibility="collapsed")

df = vehicles_df()
if df.empty:
    st.info("No vehicles yet. Use 'Simulate Entry' or the Demo POC page to add entries.")
else:
    # Apply filter
    if filt == "Parked":
        df = df[df["Status"] == "parked"]
    elif filt == "Exited":
        df = df[df["Status"] == "paid"]
    elif filt == "Alerts":
        df = df[df["Alert"] == True]

    # Apply search
    if search:
        mask = (df["Vehicle"].str.contains(search.upper(), na=False) |
                df["Owner"].str.contains(search, case=False, na=False))
        df = df[mask]

    if df.empty:
        st.info("No records match the filter.")
    else:
        # Render rows
        header = st.columns([2, 2, 1.2, 1.2, 1, 1.2, 1.5])
        for h, label in zip(header, ["Vehicle", "Owner", "Entry", "Duration", "Fee (₹)", "Method", "Status"]):
            h.markdown(f"<span style='font-size:0.68rem;color:#6b6b8a;text-transform:uppercase;letter-spacing:1px;'>{label}</span>", unsafe_allow_html=True)
        st.markdown("<hr style='margin:4px 0 8px; border-color:#2a2a3a;'>", unsafe_allow_html=True)

        for _, row in df.iterrows():
            is_alert = row["Alert"]
            bg = "background:#1c0a0a;border-left:3px solid #f87171;" if is_alert else ""
            cols = st.columns([2, 2, 1.2, 1.2, 1, 1.2, 1.5])
            with cols[0]:
                st.markdown(f"<span class='mono' style='font-size:0.85rem;color:#f0b429;'>{row['Vehicle']}</span>", unsafe_allow_html=True)
            with cols[1]:
                st.markdown(f"<span style='font-size:0.85rem;'>{row['Owner']}</span>", unsafe_allow_html=True)
            with cols[2]:
                st.markdown(f"<span style='font-size:0.8rem;color:#6b6b8a;'>{row['Entry']}</span>", unsafe_allow_html=True)
            with cols[3]:
                st.markdown(f"<span style='font-size:0.82rem;'>{row['Duration']}</span>", unsafe_allow_html=True)
            with cols[4]:
                st.markdown(f"<span style='font-size:0.82rem;font-family:DM Mono,monospace;'>₹{row['Fee (₹)']}</span>", unsafe_allow_html=True)
            with cols[5]:
                st.markdown(f"<span style='font-size:0.75rem;color:#6b6b8a;'>{row['Method']}</span>", unsafe_allow_html=True)
            with cols[6]:
                if is_alert:
                    st.markdown("<span class='pill-alert'>⚠ LONG STAY</span>", unsafe_allow_html=True)
                elif row["Status"] == "parked":
                    st.markdown("<span class='pill-parked'>PARKED</span>", unsafe_allow_html=True)
                else:
                    st.markdown("<span class='pill-paid'>EXITED</span>", unsafe_allow_html=True)
            st.markdown("<hr style='margin:4px 0;border-color:#1c1c28;'>", unsafe_allow_html=True)

    # Export
    st.markdown("")
    all_df = vehicles_df().drop(columns=["idx","Alert"])
    csv = all_df.to_csv(index=False)
    st.download_button(
        "⬇ Export Full Log (CSV)",
        data=csv,
        file_name=f"parking_log_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
    )
