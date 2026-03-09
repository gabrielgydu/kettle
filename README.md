# Kettle

Web controller for the Xiaomi Chunmi Health Pot (chunmi.health_pot.a1) over MIoT/LAN.

## Features

- Boil, keep-warm, and stop controls
- Boost mode — full-power boil then software thermostat for precise non-75°C targets
- Schedule heating at a specific time
- Real-time status polling (temperature, phase, faults)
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

Use the [python-miio](https://github.com/rytilahti/python-miio) `miiocli cloud` command or Xiaomi cloud API to obtain your device's IP, token, and DID.
