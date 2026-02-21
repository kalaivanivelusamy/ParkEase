import streamlit as st
import urllib.parse
import config
from utils import init_session, get_settings, wa_link

st.set_page_config(
    page_title="ParkEase — Smart Parking",
    page_icon="🚗",
    layout="centered",
    initial_sidebar_state="collapsed",
)

init_session()
s = get_settings()

# ── STYLES ────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .hero { background: linear-gradient(135deg, #0a0a0f 0%, #1c1c28 100%);
          border-radius: 16px; padding: 48px 32px; text-align: center; margin-bottom: 32px; }
  .hero h1 { font-family: 'Syne', sans-serif; font-size: 2.6rem; font-weight: 800;
              color: #f0b429; margin-bottom: 8px; }
  .hero p  { color: #9999bb; font-size: 1.05rem; line-height: 1.7; }
  .problem-box { background: #1c0a0a; border: 1px solid #5a1a1a; border-radius: 12px;
                 padding: 20px 24px; margin-bottom: 12px; }
  .problem-box h4 { color: #f87171; margin-bottom: 6px; font-size: 1rem; }
  .problem-box p  { color: #cc8888; font-size: 0.88rem; line-height: 1.6; margin: 0; }
  .solution-box { background: #0a1c0a; border: 1px solid #1a5a1a; border-radius: 12px;
                  padding: 20px 24px; margin-bottom: 12px; }
  .solution-box h4 { color: #4ade80; margin-bottom: 6px; font-size: 1rem; }
  .solution-box p  { color: #88cc88; font-size: 0.88rem; line-height: 1.6; margin: 0; }
  .step-card { background: #13131a; border: 1px solid #2a2a3a; border-radius: 12px;
               padding: 20px; text-align: center; height: 100%; }
  .step-num  { background: #f0b429; color: #000; width: 32px; height: 32px;
               border-radius: 50%; font-weight: 800; font-size: 0.9rem;
               display: inline-flex; align-items: center; justify-content: center;
               margin-bottom: 10px; }
  .step-card h4 { color: #e8e8f0; font-size: 0.95rem; margin-bottom: 6px; }
  .step-card p  { color: #6b6b8a; font-size: 0.8rem; line-height: 1.5; margin: 0; }
  .stat-big { font-family: 'Syne', sans-serif; font-size: 2.2rem; font-weight: 800;
              color: #f0b429; }
  .stat-label { color: #6b6b8a; font-size: 0.8rem; }
  .section-title { font-family: 'Syne', sans-serif; font-size: 1.4rem; font-weight: 700;
                   color: #e8e8f0; margin: 32px 0 16px; }
  .trial-box { background: linear-gradient(135deg, #1c1c0a, #13131a);
               border: 2px solid #f0b429; border-radius: 16px; padding: 32px; }
  .trial-box h2 { font-family: 'Syne', sans-serif; color: #f0b429; font-size: 1.5rem;
                  font-weight: 800; margin-bottom: 6px; }
  .trial-box p { color: #9999bb; font-size: 0.88rem; margin-bottom: 20px; }
  .stButton > button { background: #f0b429 !important; color: #000 !important;
                       font-weight: 700 !important; border: none !important;
                       border-radius: 10px !important; padding: 12px 28px !important;
                       font-size: 1rem !important; width: 100% !important; }
  .stButton > button:hover { background: #ffd166 !important; }
  .stTextInput > div > div > input { background: #13131a !important;
    border: 1px solid #2a2a3a !important; color: #e8e8f0 !important; border-radius: 8px !important; }
  .stSelectbox > div > div { background: #13131a !important; border: 1px solid #2a2a3a !important;
                              color: #e8e8f0 !important; border-radius: 8px !important; }
  .success-banner { background: #0a1c0a; border: 2px solid #4ade80; border-radius: 12px;
                    padding: 24px; text-align: center; }
  .success-banner h3 { color: #4ade80; font-size: 1.2rem; margin-bottom: 8px; }
  .success-banner p { color: #88cc88; font-size: 0.88rem; margin: 0; }
</style>
""", unsafe_allow_html=True)

# ── HERO ──────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🚗 ParkEase</h1>
  <p>Smart parking management for vehicle sheds.<br>
     No paper tickets. No manual entry. No queues.<br>
     <strong style="color:#e8e8f0;">One QR scan and you're done.</strong></p>
</div>
""", unsafe_allow_html=True)

# ── PROBLEM vs SOLUTION ───────────────────────────────────
st.markdown('<div class="section-title">The Problem Today</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    st.markdown("""
    <div class="problem-box">
      <h4>🚗 For Vehicle Owners</h4>
      <p>Can't leave immediately after parking. Must walk to the counter, wait while
      details are manually typed and a paper ticket is printed. Same process in reverse at exit.</p>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown("""
    <div class="problem-box">
      <h4>🏪 For Shed Owners</h4>
      <p>Manual entry is slow and error-prone. Vehicles park without entry.
      No real-time visibility. Paper records are hard to track. Revenue leaks through the gaps.</p>
    </div>""", unsafe_allow_html=True)

st.markdown('<div class="section-title">The ParkEase Solution</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    st.markdown("""
    <div class="solution-box">
      <h4>✅ For Vehicle Owners</h4>
      <p>Scan QR at entrance → WhatsApp opens with message pre-filled → tap Send → walk away.
      5 seconds total. Pay digitally at exit. No paper, no counter, no waiting.</p>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown("""
    <div class="solution-box">
      <h4>✅ For Shed Owners</h4>
      <p>Every entry auto-logged. Live dashboard. Revenue tracked. Alerts for long-stay vehicles.
      Exit verification ensures no vehicle leaves without paying. Works via WhatsApp — no app needed.</p>
    </div>""", unsafe_allow_html=True)

# ── HOW IT WORKS ──────────────────────────────────────────
st.markdown('<div class="section-title">How It Works</div>', unsafe_allow_html=True)
cols = st.columns(3)
steps = [
    ("1", "Scan QR at Entrance", "Vehicle owner scans the QR sticker at the shed gate. WhatsApp opens with their message pre-filled. They tap Send."),
    ("2", "Instant Dashboard Log", "The shed owner's dashboard logs the entry automatically. Slot assigned. Timer starts. Fee calculating."),
    ("3", "Pay & Exit", "At exit, shed owner looks up the vehicle, fee is shown, owner pays via UPI/cash. Vehicle released. Done."),
]
for col, (num, title, desc) in zip(cols, steps):
    with col:
        st.markdown(f"""
        <div class="step-card">
          <div class="step-num">{num}</div>
          <h4>{title}</h4>
          <p>{desc}</p>
        </div>""", unsafe_allow_html=True)

# ── STATS ─────────────────────────────────────────────────
st.markdown('<div class="section-title">Why It Works</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
stats = [("5 sec", "Check-in time"), ("₹0", "App cost to owner"), ("100%", "Entry capture rate"), ("1 week", "Free trial")]
for col, (val, lbl) in zip([c1,c2,c3,c4], stats):
    with col:
        st.markdown(f'<div style="text-align:center"><div class="stat-big">{val}</div><div class="stat-label">{lbl}</div></div>', unsafe_allow_html=True)

st.markdown("---")

# ── FREE TRIAL FORM ───────────────────────────────────────
st.markdown("""
<div class="trial-box">
  <h2>🎯 Start Your Free 1-Week Trial</h2>
  <p>No payment. No commitment. We set it up for you and you try it live at your shed for 7 days.</p>
</div>
""", unsafe_allow_html=True)
st.markdown("")

if "signup_done" not in st.session_state:
    st.session_state.signup_done = False

if not st.session_state.signup_done:
    with st.form("trial_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            owner_name  = st.text_input("Your Name *", placeholder="e.g. Kumar Rajan")
            shed_name   = st.text_input("Shed Name *", placeholder="e.g. Kumar Vehicle Shed")
        with c2:
            phone       = st.text_input("WhatsApp Number *", placeholder="e.g. 9876543210")
            slots       = st.selectbox("Number of Parking Slots", ["1-20", "21-50", "51-100", "100+"])
        location    = st.text_input("City / Area", placeholder="e.g. Udumalaippettai, Tamil Nadu")
        submit      = st.form_submit_button("🚀 Start Free Trial — Request Now")

        if submit:
            if not owner_name or not shed_name or not phone:
                st.error("Please fill in all required fields (*)")
            elif len(phone.strip()) < 10:
                st.error("Please enter a valid 10-digit WhatsApp number")
            else:
                # Save signup
                import datetime as dt
                signup = {
                    "name":     owner_name,
                    "shed":     shed_name,
                    "phone":    phone,
                    "slots":    slots,
                    "location": location,
                    "time":     dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
                st.session_state.signups.append(signup)
                st.session_state.signup_done = True
                st.session_state.signup_wa = wa_link(
                    vehicle="",
                    owner=owner_name,
                    shed=shed_name
                ).replace(
                    urllib.parse.quote(f"PARK\nVehicle: \nShed: {shed_name}\nName: {owner_name}"),
                    urllib.parse.quote(
                        f"NEW TRIAL SIGNUP 🎉\nName: {owner_name}\nShed: {shed_name}\nPhone: {phone}\nSlots: {slots}\nLocation: {location}"
                    )
                )
                st.rerun()
else:
    # Build the WA notification link fresh
    signups = st.session_state.signups
    if signups:
        last = signups[-1]
        msg = (f"NEW TRIAL SIGNUP 🎉\n"
               f"Name: {last['name']}\n"
               f"Shed: {last['shed']}\n"
               f"Phone: {last['phone']}\n"
               f"Slots: {last['slots']}\n"
               f"Location: {last['location']}")
        wa_url = f"https://wa.me/{config.SHED_WA_NUMBER}?text={urllib.parse.quote(msg)}"
        st.markdown(f"""
        <div class="success-banner">
          <h3>🎉 Request Received!</h3>
          <p>Thank you <strong>{last['name']}</strong>! We'll WhatsApp you within 2 hours to set up <strong>{last['shed']}</strong>.<br>
          Click below to send us a quick confirmation message.</p>
        </div>""", unsafe_allow_html=True)
        st.markdown("")
        st.markdown(f"""
        <a href="{wa_url}" target="_blank">
          <button style="background:#25d366;color:#000;border:none;border-radius:10px;
                         padding:14px 28px;font-size:1rem;font-weight:700;width:100%;cursor:pointer;">
            💬 Send WhatsApp Confirmation
          </button>
        </a>""", unsafe_allow_html=True)
        st.markdown("")
        if st.button("← Submit Another Request"):
            st.session_state.signup_done = False
            st.rerun()

# ── FOOTER ────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"""
<div style="text-align:center; color:#6b6b8a; font-size:0.8rem; padding:12px 0;">
  ParkEase · Smart Parking for Vehicle Sheds ·
  <a href="https://wa.me/{config.SHED_WA_NUMBER}" target="_blank" style="color:#25d366;">💬 WhatsApp Us</a>
</div>""", unsafe_allow_html=True)
