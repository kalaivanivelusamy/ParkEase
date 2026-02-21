import streamlit as st
import qrcode
import qrcode.image.svg
from io import BytesIO
import base64
import urllib.parse
from datetime import datetime
import config
from utils import (init_session, get_settings, demo_guard,
                   add_vehicle, wa_link, wa_generic_link,
                   get_vehicles, get_fee_for, fmt_duration, checkout_vehicle)

st.set_page_config(page_title="Demo POC — ParkEase", page_icon="🚗", layout="wide")

init_session()
demo_guard()   # ← stops page if trial expired/disabled
s = get_settings()

# ── STYLES ────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Mono:wght@500&family=DM+Sans:wght@400;500&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .page-title { font-family:'Syne',sans-serif; font-size:1.8rem; font-weight:800; color:#f0b429; }
  .page-sub   { color:#6b6b8a; font-size:0.85rem; margin-top:2px; }
  .panel      { background:#13131a; border:1px solid #2a2a3a; border-radius:14px; padding:22px; }
  .panel h3   { font-family:'Syne',sans-serif; font-size:1rem; font-weight:700; color:#e8e8f0; margin-bottom:4px; }
  .panel p    { color:#6b6b8a; font-size:0.8rem; line-height:1.5; margin-bottom:12px; }
  .qr-wrap    { background:#fff; border-radius:12px; padding:16px; display:inline-block; }
  .mono       { font-family:'DM Mono',monospace; letter-spacing:2px; color:#f0b429; font-size:1.1rem; }
  .status-parked { background:rgba(96,165,250,0.12); color:#60a5fa;
                   border:1px solid rgba(96,165,250,0.25); border-radius:20px;
                   padding:3px 12px; font-size:0.75rem; display:inline-block; }
  .status-paid   { background:rgba(74,222,128,0.12); color:#4ade80;
                   border:1px solid rgba(74,222,128,0.25); border-radius:20px;
                   padding:3px 12px; font-size:0.75rem; display:inline-block; }
  .fee-box    { background:#1c1c0a; border:1px solid #3a3a1a; border-radius:10px;
                padding:12px 16px; display:flex; justify-content:space-between; align-items:center; }
  .fee-label  { color:#6b6b8a; font-size:0.82rem; }
  .fee-val    { font-family:'Syne',sans-serif; font-size:1.3rem; font-weight:800; color:#f0b429; }
  .alert-box  { background:#1c0a0a; border:1px solid #5a1a1a; border-radius:10px;
                padding:10px 14px; color:#f87171; font-size:0.82rem; }
  .wa-btn     { display:block; background:#25d366; color:#000; font-weight:700;
                border-radius:10px; padding:12px; text-align:center;
                text-decoration:none; font-size:0.95rem; margin-top:10px; }
  .wa-btn:hover { background:#1fba58; }
  .info-strip { background:rgba(37,211,102,0.06); border:1px solid rgba(37,211,102,0.2);
                border-radius:10px; padding:10px 14px; font-size:0.78rem; color:#25d366;
                line-height:1.7; }
  .sim-badge  { background:rgba(240,180,41,0.08); border:1px dashed rgba(240,180,41,0.35);
                border-radius:8px; padding:6px 12px; font-size:0.7rem; color:#f0b429;
                text-align:center; margin-bottom:10px; }
  .stButton > button { border-radius:10px !important; font-weight:600 !important; }
  .download-btn { background:#1c1c28; border:1px solid #2a2a3a; color:#e8e8f0;
                  border-radius:8px; padding:8px 16px; font-size:0.8rem; cursor:pointer; }
</style>
""", unsafe_allow_html=True)

# ── HEADER ────────────────────────────────────────────────
st.markdown(f'<div class="page-title">🚗 Demo POC</div>', unsafe_allow_html=True)
st.markdown(f'<div class="page-sub">Live demo for <strong>{s["shed_name"]}</strong> · ₹{s["rate"]}/{s["rate_mode"]} · {s["capacity"]} slots</div>', unsafe_allow_html=True)
st.markdown("")

# ── QR GENERATOR ─────────────────────────────────────────
def make_qr_png(url: str) -> bytes:
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def qr_img_html(png_bytes):
    b64 = base64.b64encode(png_bytes).decode()
    return f'<div class="qr-wrap"><img src="data:image/png;base64,{b64}" width="200"/></div>'

# ════════════════════════════════════════════════════
# TAB LAYOUT
# ════════════════════════════════════════════════════
tab1, tab2, tab3 = st.tabs(["📲 QR Check-In", "🚗 Vehicle Owner View", "🚪 Exit & Pay"])

# ── TAB 1: QR CODES ───────────────────────────────────────
with tab1:
    st.markdown("### QR Code Generator")
    st.markdown('<div class="sim-badge">ℹ️ These are REAL QR codes — scan with your phone camera to open WhatsApp</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2, gap="large")

    # Generic shed QR
    with col_a:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**🏪 Generic Shed QR**")
        st.markdown('<p>Print this and stick at your shed entrance. Anyone scans it — WhatsApp opens with a pre-filled template. They fill in their vehicle number and send.</p>', unsafe_allow_html=True)

        generic_url = wa_generic_link(s["shed_name"])
        generic_png = make_qr_png(generic_url)

        st.markdown(qr_img_html(generic_png), unsafe_allow_html=True)
        st.markdown(f"""
        <div class="info-strip" style="margin-top:12px;">
          ✅ Scan → WhatsApp opens<br>
          ✅ Message pre-filled with template<br>
          ✅ Owner types vehicle number → Send<br>
          📍 Shed: <strong>{s['shed_name']}</strong>
        </div>""", unsafe_allow_html=True)

        st.markdown("")
        st.download_button(
            "⬇ Download Shed QR (PNG)",
            data=generic_png,
            file_name=f"shed_qr_{s['shed_name'].replace(' ','_')}.png",
            mime="image/png",
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    # Personal QR generator
    with col_b:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**👤 Personal Vehicle QR**")
        st.markdown('<p>Generate a personal QR for each regular customer. Their name and vehicle number are pre-filled — they just scan and tap Send. Zero typing.</p>', unsafe_allow_html=True)

        p_name    = st.text_input("Owner Name", placeholder="e.g. Ravi Kumar", key="p_name")
        p_vehicle = st.text_input("Vehicle Number", placeholder="e.g. TN 39 AB 1234", key="p_vehicle").upper()

        if p_name and p_vehicle:
            personal_url = wa_link(vehicle=p_vehicle, owner=p_name, shed=s["shed_name"])
            personal_png = make_qr_png(personal_url)
            st.markdown(qr_img_html(personal_png), unsafe_allow_html=True)

            st.markdown(f"""
            <div class="info-strip" style="margin-top:12px;">
              ✅ Scan → WhatsApp opens<br>
              ✅ Message: PARK · {p_vehicle} · {p_name}<br>
              ✅ One tap Send — zero typing
            </div>""", unsafe_allow_html=True)

            st.markdown("")
            st.download_button(
                f"⬇ Download QR for {p_vehicle}",
                data=personal_png,
                file_name=f"qr_{p_vehicle.replace(' ','_')}.png",
                mime="image/png",
                use_container_width=True,
            )
        else:
            st.markdown("""
            <div style="background:#1c1c28; border:2px dashed #2a2a3a; border-radius:12px;
                        padding:40px; text-align:center; color:#6b6b8a; font-size:0.85rem;">
              Enter name and vehicle number above to generate QR
            </div>""", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # Message preview
    st.markdown("---")
    st.markdown("### 📱 What the WhatsApp Message Looks Like")
    mc1, mc2 = st.columns(2)
    with mc1:
        st.markdown("**Generic QR message (owner fills vehicle number):**")
        st.code(f"""PARK
Vehicle: [YOUR VEHICLE NUMBER]
Shed: {s['shed_name']}
Name: [YOUR NAME]""", language=None)
    with mc2:
        nm = p_name or "Ravi Kumar"
        vh = p_vehicle or "TN 39 AB 1234"
        st.markdown("**Personal QR message (all pre-filled, just tap Send):**")
        st.code(f"""PARK
Vehicle: {vh}
Shed: {s['shed_name']}
Name: {nm}""", language=None)

# ── TAB 2: VEHICLE OWNER VIEW ─────────────────────────────
with tab2:
    st.markdown("### 🚗 Vehicle Owner Check-In Simulator")
    st.markdown('<div class="sim-badge">🎭 SIMULATION — simulates what happens after WhatsApp message is received by the system</div>', unsafe_allow_html=True)

    oc1, oc2 = st.columns([1, 1], gap="large")

    with oc1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Check In**")
        ci_name    = st.text_input("Owner Name", placeholder="Ravi Kumar", key="ci_name")
        ci_vehicle = st.text_input("Vehicle Number", placeholder="TN 39 AB 1234", key="ci_vehicle").upper()
        ci_method  = st.radio("Check-in Method", ["QR Scan", "WhatsApp", "Manual"], horizontal=True, key="ci_method")

        # Show real WA link if WhatsApp selected
        if ci_method == "WhatsApp" and ci_name and ci_vehicle:
            real_url = wa_link(vehicle=ci_vehicle, owner=ci_name, shed=s["shed_name"])
            st.markdown(f"""
            <div class="info-strip">
              This is what vehicle owner does in real life:<br>
              Scan QR → WhatsApp opens → tap Send
            </div>
            <a class="wa-btn" href="{real_url}" target="_blank">
              💬 Open WhatsApp (Real — sends to {s['wa_number'][-4:]})
            </a>""", unsafe_allow_html=True)
            st.markdown("")

        if st.button("✅ Simulate Check-In", use_container_width=True, type="primary"):
            if not ci_name or not ci_vehicle:
                st.error("Enter name and vehicle number")
            else:
                # Check not already parked
                existing = [v for v in get_vehicles()
                            if v["vehicle"] == ci_vehicle and v["status"] == "parked"]
                if existing:
                    st.warning(f"⚠️ {ci_vehicle} is already checked in!")
                else:
                    rec = add_vehicle(ci_vehicle, ci_name, method=ci_method)
                    st.success(f"✅ Checked in! Slot **{rec['slot']}** assigned.")
                    st.balloons()

        st.markdown("</div>", unsafe_allow_html=True)

    with oc2:
        # Show currently parked vehicles
        parked = [v for v in get_vehicles() if v["status"] == "parked"]
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown(f"**Currently Parked — {len(parked)} vehicle(s)**")

        if not parked:
            st.markdown('<p style="color:#6b6b8a; font-size:0.85rem;">No vehicles checked in yet.</p>', unsafe_allow_html=True)
        else:
            for v in parked[:5]:  # show latest 5
                fee  = get_fee_for(v)
                dur  = fmt_duration(v["entry_time"])
                alert_hrs = s["alert_hrs"]
                hrs_parked = (datetime.now() - v["entry_time"]).total_seconds() / 3600
                st.markdown(f"""
                <div style="background:#1c1c28; border:1px solid #2a2a3a; border-radius:10px;
                            padding:12px 14px; margin-bottom:8px;">
                  <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="mono">{v['vehicle']}</span>
                    <span class="status-parked">PARKED</span>
                  </div>
                  <div style="font-size:0.75rem; color:#6b6b8a; margin-top:4px;">
                    {v['owner']} · Slot {v['slot']} · {dur} · via {v['method']}
                  </div>
                  <div class="fee-box" style="margin-top:8px;">
                    <span class="fee-label">Est. Fee</span>
                    <span class="fee-val">₹{fee}</span>
                  </div>
                  {"<div class='alert-box' style='margin-top:6px;'>⚠️ Long stay — parked over " + str(alert_hrs) + " hours!</div>" if hrs_parked > alert_hrs else ""}
                </div>""", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

# ── TAB 3: EXIT & PAY ─────────────────────────────────────
with tab3:
    st.markdown("### 🚪 Exit Verification & Payment")
    st.markdown("Shed owner looks up vehicle number at exit gate. System shows fee. Owner pays. Vehicle released.")
    st.markdown("")

    ec1, ec2 = st.columns([1, 1], gap="large")

    with ec1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Look Up Vehicle**")
        exit_vehicle = st.text_input("Enter Vehicle Number", placeholder="TN 39 AB 1234", key="exit_v").upper()

        found_idx = None
        found_rec = None
        if exit_vehicle:
            for i, v in enumerate(get_vehicles()):
                if v["vehicle"] == exit_vehicle and v["status"] == "parked":
                    found_idx = i
                    found_rec = v
                    break

        if exit_vehicle and found_rec:
            fee  = get_fee_for(found_rec)
            dur  = fmt_duration(found_rec["entry_time"])
            st.markdown(f"""
            <div style="background:#0a1c0a; border:1px solid #1a5a1a; border-radius:10px; padding:14px; margin:10px 0;">
              <div class="mono">{found_rec['vehicle']}</div>
              <div style="font-size:0.8rem; color:#88cc88; margin-top:4px;">
                {found_rec['owner']} · Slot {found_rec['slot']}<br>
                Entry: {found_rec['entry_time'].strftime('%I:%M %p')} · Duration: {dur}
              </div>
              <div class="fee-box" style="margin-top:10px; background:#0d2a0d;">
                <span class="fee-label">Total Fee</span>
                <span class="fee-val">₹{fee}</span>
              </div>
            </div>""", unsafe_allow_html=True)

            pay_method = st.radio("Payment Method", ["UPI", "Card", "Cash"], horizontal=True, key="pay_m")
            if st.button("✅ Confirm Payment & Release", use_container_width=True, type="primary"):
                final_fee = checkout_vehicle(found_idx, pay_method)
                st.success(f"🎉 Payment of ₹{final_fee} received via {pay_method}. Vehicle released!")
                st.rerun()

        elif exit_vehicle:
            st.markdown(f"""
            <div class="alert-box">
              ⚠️ <strong>{exit_vehicle}</strong> not found in system.<br><br>
              Vehicle may have parked without check-in. Use manual entry below.
            </div>""", unsafe_allow_html=True)
            st.markdown("")
            st.markdown("**Manual Entry for Unregistered Vehicle**")
            me_owner = st.text_input("Owner Name (if known)", placeholder="Unknown", key="me_owner")
            me_note  = st.text_input("Note", placeholder="e.g. Parked ~9am, no check-in", key="me_note")
            if st.button("Add & Proceed to Payment", use_container_width=True):
                rec = add_vehicle(exit_vehicle, me_owner or "Unknown", method="Manual (Exit)")
                rec["note"] = me_note
                st.success(f"Added {exit_vehicle}. Refresh to process payment.")
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    with ec2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**🧮 Headcount Check**")
        st.markdown('<p>Count the physical vehicles in the shed and enter below. System will flag the gap — those are vehicles parked without check-in.</p>', unsafe_allow_html=True)

        parked_in_system = len([v for v in get_vehicles() if v["status"] == "parked"])
        physical = st.number_input("Physical vehicles in shed right now", min_value=0, value=parked_in_system, key="headcount")

        gap = physical - parked_in_system
        if gap > 0:
            st.markdown(f"""
            <div class="alert-box">
              ⚠️ <strong>{gap} vehicle(s)</strong> parked without check-in.<br>
              Walk the shed, note their numbers, and add them manually using the lookup above.
            </div>""", unsafe_allow_html=True)
        elif gap < 0:
            st.markdown(f"""
            <div style="background:#1c1c0a; border:1px solid #3a3a1a; border-radius:10px; padding:10px 14px; color:#f0b429; font-size:0.82rem;">
              ℹ️ System shows {abs(gap)} more than physical count. Some may have exited without check-out.
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:#0a1c0a; border:1px solid #1a5a1a; border-radius:10px; padding:10px 14px; color:#4ade80; font-size:0.82rem;">
              ✅ Physical count matches system. All good!
            </div>""", unsafe_allow_html=True)

        st.markdown(f"""
        <div style="margin-top:14px; font-size:0.78rem; color:#6b6b8a; line-height:1.8;">
          📊 System count: <strong style="color:#e8e8f0;">{parked_in_system}</strong> parked<br>
          🏁 Physical count: <strong style="color:#e8e8f0;">{physical}</strong><br>
          🔍 Gap: <strong style="color:{'#f87171' if gap > 0 else '#4ade80'};">{gap}</strong>
        </div>""", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)
