from datetime import datetime

# ── DEMO ACCESS CONTROL ──────────────────────────────────
DEMO_ENABLED = True
DEMO_EXPIRY  = "2026-03-01"   # Auto-disables after this date (YYYY-MM-DD)

# ── SHED DEFAULTS ────────────────────────────────────────
SHED_NAME       = "Demo Shed"
SHED_WA_NUMBER  = "919538968245"   # Country code + number, no +
SHED_CAPACITY   = 50

# ── PRICING DEFAULTS ─────────────────────────────────────
RATE_MODE   = "day"   # "day" or "hour"
RATE_AMOUNT = 15      # ₹ per day or per hour
GRACE_MINS  = 15      # free grace period in minutes
OVERNIGHT   = 15      # extra ₹ if parked past midnight

# ── ALERT THRESHOLD ──────────────────────────────────────
ALERT_HRS = 8         # flag vehicles parked longer than this

# ── ADMIN ────────────────────────────────────────────────
ADMIN_PASSWORD = "parkease2024"

# ── HELPER ───────────────────────────────────────────────
def demo_is_live():
    if not DEMO_ENABLED:
        return False
    try:
        expiry = datetime.strptime(DEMO_EXPIRY, "%Y-%m-%d")
        return datetime.now() < expiry
    except Exception:
        return False
