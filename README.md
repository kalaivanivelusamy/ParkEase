# ParkEase — Smart Parking Management

## Project Structure

```
parkease/
├── app.py                  ← Landing page (always public)
├── pages/
│   ├── 1_Demo_POC.py       ← QR generator + check-in demo
│   ├── 2_Dashboard.py      ← Live parking log & stats
│   └── 3_Admin.py          ← Password-protected admin panel
├── config.py               ← Master switches
├── utils.py                ← Shared helpers
├── requirements.txt
└── README.md
```

---

## Deploy to Streamlit Cloud (Free) — 5 Steps

### Step 1 — Push to GitHub
Create a new GitHub repository and push this entire folder to it.

```bash
git init
git add .
git commit -m "Initial ParkEase app"
git remote add origin https://github.com/YOUR_USERNAME/parkease.git
git push -u origin main
```

### Step 2 — Go to Streamlit Cloud
Visit: https://share.streamlit.io
Sign in with your GitHub account.

### Step 3 — Deploy
- Click **"New app"**
- Select your repository: `YOUR_USERNAME/parkease`
- Branch: `main`
- Main file path: `app.py`
- Click **Deploy**

### Step 4 — Get Your URL
Streamlit gives you a URL like:
`https://parkease.streamlit.app`

Share this with shed owners for the demo and trial signup.

### Step 5 — Any Updates
Push changes to GitHub → Streamlit auto-redeploys in ~60 seconds.

---

## Admin Panel

URL: `https://parkease.streamlit.app/Admin`
Default password: `parkease2024`

**Change the password** in `config.py`:
```python
ADMIN_PASSWORD = "your_new_password"
```

---

## Disable a Trial

### Option A — Admin Panel (no code needed)
1. Go to `/Admin` → Log in
2. Click **"⛔ Disable Now"** or set expiry date
3. Done — demo pages instantly show "Trial Ended"

### Option B — Auto Expiry (no action needed)
Set `DEMO_EXPIRY = "2026-03-01"` in `config.py`.
After that date, demo pages auto-disable.

### Option C — Edit config.py and redeploy
```python
DEMO_ENABLED = False
```
Push to GitHub → redeploys in 60 seconds.

---

## WhatsApp Integration

The QR codes encode real `wa.me` links. When scanned:
1. Phone camera reads the QR
2. WhatsApp opens with pre-filled message
3. User taps Send
4. Message arrives at `+91 9538968245`

**No WhatsApp API needed. Zero cost.**

---

## Pricing Config

Edit `config.py`:
```python
RATE_MODE   = "day"   # "day" or "hour"
RATE_AMOUNT = 15      # ₹ per day or per hour
GRACE_MINS  = 15      # free grace period
```

Or change via **Admin → Shed Settings** (live, no redeploy needed).
# ParkEase
