# Kettle

Web controller for the Xiaomi Chunmi Health Pot (chunmi.health_pot.a1) over MIoT/LAN.

## Features

- Boil, keep-warm, and stop controls
- Boost mode — full-power boil then software thermostat for precise non-75°C targets
- Schedule heating at a specific time
- Real-time status polling (temperature, phase, faults)
- Auto-discovery — if the kettle's IP changes (e.g. after a power cycle), the backend discovers it on LAN via mIoT broadcast and updates `.env` automatically
- PWA frontend with offline support

## Stack

- **Backend**: FastAPI + python-miio, APScheduler
- **Frontend**: React 19, Tailwind CSS 4, Vite, Motion

## Setup

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in KETTLE_IP, KETTLE_TOKEN, KETTLE_DID
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run build          # output goes to dist/, served by FastAPI
```

### Systemd (optional)

```bash
cp kettle.service ~/.config/systemd/user/
systemctl --user enable --now kettle
```

## Getting device credentials

Included helper scripts automate extracting credentials from the Xiaomi cloud:

1. Set `XIAOMI_EMAIL` and `XIAOMI_PASSWORD` in `.env`
2. Run `python extract_token.py` — logs in, handles 2FA, and prints your `userId`, `serviceToken`, devices list (IP, token, DID)
3. Alternatively, if you already have cloud tokens, set `XIAOMI_USER_ID`, `XIAOMI_SERVICE_TOKEN`, and `XIAOMI_SSECURITY` in `.env` and run `python get_devices.py`

Copy the device's IP, token, and DID into your `.env` as `KETTLE_IP`, `KETTLE_TOKEN`, and `KETTLE_DID`.
