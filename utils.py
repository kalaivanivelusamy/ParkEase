import math
import urllib.parse
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st
import config

# ── WHATSAPP ─────────────────────────────────────────────
def wa_link(vehicle="", owner="", shed=None):
    shed = shed or config.SHED_NAME
    msg = f"PARK\nVehicle: {vehicle}\nShed: {shed}\nName: {owner}"
    encoded = urllib.parse.quote(msg)
    return f"https://wa.me/{config.SHED_WA_NUMBER}?text={encoded}"

def wa_generic_link(shed=None):
    shed = shed or config.SHED_NAME
    msg = f"PARK\nVehicle: [YOUR VEHICLE NUMBER]\nShed: {shed}\nName: [YOUR NAME]"
    encoded = urllib.parse.quote(msg)
    return f"https://wa.me/{config.SHED_WA_NUMBER}?text={encoded}"

# ── FEE CALCULATION ───────────────────────────────────────
def calc_fee(entry_time: datetime, exit_time: datetime = None,
             rate_mode=None, rate=None, grace=None) -> int:
    rate_mode = rate_mode or config.RATE_MODE
    rate      = rate      if rate is not None else config.RATE_AMOUNT
    grace     = grace     if grace is not None else config.GRACE_MINS
    exit_time = exit_time or datetime.now()

    total_min = max(0, (exit_time - entry_time).total_seconds() / 60)
    if total_min <= grace:
        return 0

    if rate_mode == "day":
        days = max(1, math.ceil((exit_time - entry_time).total_seconds() / 86400))
        return days * rate
    else:
        hrs = math.ceil((total_min - grace) / 60)
        return max(rate, hrs * rate)

def fmt_duration(entry_time: datetime, exit_time: datetime = None) -> str:
    exit_time = exit_time or datetime.now()
    total_min = int((exit_time - entry_time).total_seconds() / 60)
    h, m = divmod(total_min, 60)
    return f"{h}h {m}m"

# ── SESSION DATA STORE ────────────────────────────────────
def init_session():
    if "vehicles" not in st.session_state:
        st.session_state.vehicles = []        # list of dicts
    if "signups" not in st.session_state:
        st.session_state.signups = []
    if "settings" not in st.session_state:
        st.session_state.settings = {
            "shed_name":  config.SHED_NAME,
            "wa_number":  config.SHED_WA_NUMBER,
            "capacity":   config.SHED_CAPACITY,
            "rate_mode":  config.RATE_MODE,
            "rate":       config.RATE_AMOUNT,
            "grace":      config.GRACE_MINS,
            "overnight":  config.OVERNIGHT,
            "alert_hrs":  config.ALERT_HRS,
            "demo_enabled": config.DEMO_ENABLED,
            "demo_expiry":  config.DEMO_EXPIRY,
        }
    if "today_revenue" not in st.session_state:
        st.session_state.today_revenue  = 0
    if "today_digital" not in st.session_state:
        st.session_state.today_digital  = 0
    if "today_cash" not in st.session_state:
        st.session_state.today_cash     = 0
    if "admin_auth" not in st.session_state:
        st.session_state.admin_auth     = False

def get_settings():
    init_session()
    return st.session_state.settings

def get_vehicles():
    init_session()
    return st.session_state.vehicles

def add_vehicle(vehicle, owner, method="QR", slot=None):
    init_session()
    slots_taken = [v.get("slot") for v in st.session_state.vehicles if v["status"] == "parked"]
    if slot is None:
        for i in range(1, get_settings()["capacity"] + 1):
            s = f"A-{i}"
            if s not in slots_taken:
                slot = s
                break
    rec = {
        "vehicle":    vehicle.upper().strip(),
        "owner":      owner.strip(),
        "entry_time": datetime.now(),
        "exit_time":  None,
        "status":     "parked",
        "fee":        0,
        "method":     method,   # QR / WhatsApp / Manual
        "slot":       slot or "—",
        "note":       "",
    }
    st.session_state.vehicles.insert(0, rec)
    return rec

def get_fee_for(rec):
    if rec["fee"] > 0:
        return rec["fee"]
    s = get_settings()
    return calc_fee(rec["entry_time"], rec["exit_time"],
                    s["rate_mode"], s["rate"], s["grace"])

def checkout_vehicle(idx, pay_method):
    """Mark a parked vehicle as paid and return the fee."""
    init_session()
    rec = st.session_state.vehicles[idx]
    rec["exit_time"] = datetime.now()
    fee = get_fee_for(rec)
    rec["fee"]    = fee
    rec["status"] = "paid"
    rec["method"] = pay_method

    st.session_state.today_revenue += fee
    if pay_method == "Cash":
        st.session_state.today_cash    += fee
    else:
        st.session_state.today_digital += fee
    return fee

def vehicles_df():
    rows = []
    for i, r in enumerate(get_vehicles()):
        fee = get_fee_for(r)
        dur = fmt_duration(r["entry_time"], r["exit_time"])
        alert_hrs = get_settings()["alert_hrs"]
        is_alert  = (r["status"] == "parked" and
                     (datetime.now() - r["entry_time"]).total_seconds() / 3600 > alert_hrs)
        rows.append({
            "idx":        i,
            "Vehicle":    r["vehicle"],
            "Owner":      r["owner"],
            "Entry":      r["entry_time"].strftime("%I:%M %p"),
            "Duration":   dur,
            "Fee (₹)":    fee,
            "Method":     r["method"],
            "Slot":       r["slot"],
            "Status":     r["status"],
            "Alert":      is_alert,
        })
    return pd.DataFrame(rows)

# ── DEMO GUARD ────────────────────────────────────────────
def demo_guard():
    """Call at top of any demo page. Stops rendering if trial expired."""
    init_session()
    s = get_settings()
    enabled = s.get("demo_enabled", True)
    expiry  = s.get("demo_expiry", "2099-01-01")
    try:
        expired = datetime.now() > datetime.strptime(expiry, "%Y-%m-%d")
    except Exception:
        expired = False

    if not enabled or expired:
        st.error("⛔ Demo access has ended or been disabled.")
        st.info("📞 Contact ParkEase to upgrade to the full version.")
        st.markdown(f"[💬 WhatsApp Us](https://wa.me/{config.SHED_WA_NUMBER})")
        st.stop()
