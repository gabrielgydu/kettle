import logging
import os
from pathlib import Path

import binascii
import socket

from dotenv import load_dotenv, set_key
from miio.miot_device import MiotDevice
from miio.protocol import Message

load_dotenv()

log = logging.getLogger(__name__)

KETTLE_IP = os.getenv("KETTLE_IP", "")
KETTLE_TOKEN = os.getenv("KETTLE_TOKEN", "")
KETTLE_DID = os.getenv("KETTLE_DID", "")
ENV_PATH = Path(__file__).resolve().parent / ".env"

# MIoT spec for chunmi.health_pot.a1
# siid=2: Health Pot service
#   piid=1: status (1=Idle, 2=Running, 3=AptRunning, 4=KeepWarm,
#           5=PotOutIdle, 6=PotOutRunning, 7=PotOutAptRunning,
#           8=PotOutKeepwarm, 9=Error, 10=Updating, 11=CookFinish)
#   piid=2: fault (0=none)
#   piid=4: left_time (minutes)
#   aiid=1: start_cook (in: piid=3 cook_mode: 0=Tea,1=FruitTea,2=Tremella,3=Soup,4=BoilWater,5=KeepWarm,6=Power,7=Custom)
#   aiid=2: cancel_cooking
#
# siid=5: Custom service
#   piid=1: menu-id
#   piid=2: cook-total-time (minutes)
#   piid=3: left-time (minutes)
#   piid=4: temperature (°C, current)
#   piid=6: kw-temperature (°C, keep-warm target)
#   piid=7: ctrl-temperature (°C)
#   piid=8: auto-keepwarm (bool)
#   piid=10: power-value (1-10)
#   piid=18: cook-mode (current)
#   aiid=1: cooking-start (in: piid=16 cook-data string)
#   aiid=2: cooking-cancel

STATUS_LABELS = {
    1: "idle", 2: "heating", 3: "scheduled",
    4: "keep-warm", 5: "idle", 6: "heating",
    7: "scheduled", 8: "keep-warm",
    9: "error", 10: "updating", 11: "done",
}

HEATING_STATES = {2, 3, 6, 7}
KEEPWARM_STATES = {4, 8}


_dev: MiotDevice | None = None
_rediscovering = False


def _discover_kettle(did: str, timeout: int = 5) -> str | None:
    """Broadcast mIoT discovery and return the IP matching our device ID."""
    log.info("Discovering kettle on LAN (timeout=%ds)...", timeout)
    helobytes = bytes.fromhex(
        "21310020ffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    )
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.settimeout(timeout)
    for _ in range(3):
        s.sendto(helobytes, ("<broadcast>", 54321))
    while True:
        try:
            data, (addr, _) = s.recvfrom(1024)
            m = Message.parse(data)
            device_id = int(binascii.hexlify(m.header.value.device_id), 16)
            if str(device_id) == did:
                log.info("Found kettle at %s (did=%s)", addr, device_id)
                s.close()
                return addr
        except socket.timeout:
            break
        except Exception as e:
            log.warning("Error during discovery: %s", e)
            break
    s.close()
    return None


def ensure_reachable() -> None:
    """Check configured IP; if unreachable, discover and update .env."""
    global KETTLE_IP, _dev
    dev = MiotDevice(ip=KETTLE_IP, token=KETTLE_TOKEN)
    try:
        dev.send("miIO.info", [])
        log.info("Kettle reachable at %s", KETTLE_IP)
        return
    except Exception:
        log.warning("Kettle unreachable at %s, starting discovery...", KETTLE_IP)

    new_ip = _discover_kettle(KETTLE_DID)
    if new_ip and new_ip != KETTLE_IP:
        log.info("Updating KETTLE_IP: %s -> %s", KETTLE_IP, new_ip)
        KETTLE_IP = new_ip
        _dev = None
        set_key(str(ENV_PATH), "KETTLE_IP", new_ip)
    elif not new_ip:
        log.error("Discovery failed — kettle not found on network")


def _device() -> MiotDevice:
    global _dev
    if _dev is None:
        _dev = MiotDevice(ip=KETTLE_IP, token=KETTLE_TOKEN)
    return _dev


def _send(method: str, params):
    """Send command with auto-rediscovery on failure."""
    global _dev, _rediscovering
    try:
        return _device().send(method, params)
    except Exception:
        if _rediscovering:
            raise
        _rediscovering = True
        try:
            log.warning("Command '%s' failed, attempting rediscovery...", method)
            _dev = None
            ensure_reachable()
            return _device().send(method, params)
        finally:
            _rediscovering = False


_STATUS_PROPS = [
    {"did": "2-1", "siid": 2, "piid": 1},  # status
    {"did": "2-2", "siid": 2, "piid": 2},  # fault
    {"did": "2-4", "siid": 2, "piid": 4},  # left_time
    {"did": "5-4", "siid": 5, "piid": 4},  # temperature
    {"did": "5-6", "siid": 5, "piid": 6},  # kw_temperature
    {"did": "5-8", "siid": 5, "piid": 8},  # auto_keepwarm
]

_OFFLINE = {
    "status": "offline",
    "current_temp": 0,
    "target_temp": 0,
    "is_heating": False,
    "is_keepwarm": False,
    "left_time": 0,
    "auto_keepwarm": False,
    "fault": 0,
}


def status() -> dict:
    """Get current kettle status in a single batched request."""
    try:
        results = _send("get_properties", _STATUS_PROPS)
        vals = {}
        for r in results:
            if r.get("code") == 0:
                vals[(r["siid"], r["piid"])] = r["value"]

        raw_status = vals.get((2, 1), 0)
        return {
            "status": STATUS_LABELS.get(raw_status, f"unknown({raw_status})"),
            "current_temp": vals.get((5, 4), 0),
            "target_temp": vals.get((5, 6), 0),
            "is_heating": raw_status in HEATING_STATES,
            "is_keepwarm": raw_status in KEEPWARM_STATES,
            "left_time": vals.get((2, 4), 0),
            "auto_keepwarm": vals.get((5, 8), False),
            "fault": vals.get((2, 2), 0),
        }
    except Exception as e:
        return {**_OFFLINE, "error": str(e)}


def _call_action(siid: int, aiid: int, params: list | None = None) -> dict:
    """Call a MIoT action using raw send (more reliable than call_action_by)."""
    payload: dict = {"did": KETTLE_DID, "siid": siid, "aiid": aiid, "in": params or []}
    return _send("action", payload)


def heat_to(temp: int) -> dict:
    """Start keep-warm mode. Target temp is set via Mi Home app (read-only locally)."""
    try:
        result = _call_action(2, 1, [{"piid": 3, "value": 5}])
        ok = result.get("code") == 0
        return {"ok": ok} if ok else {"ok": False, "error": str(result)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def start_boil() -> dict:
    """Start BoilWater mode (mode=4, full power)."""
    try:
        result = _call_action(2, 1, [{"piid": 3, "value": 4}])
        ok = result.get("code") == 0
        return {"ok": ok} if ok else {"ok": False, "error": str(result)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def start_keepwarm() -> dict:
    """Start KeepWarm mode (mode=5)."""
    try:
        result = _call_action(2, 1, [{"piid": 3, "value": 5}])
        ok = result.get("code") == 0
        return {"ok": ok} if ok else {"ok": False, "error": str(result)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def stop() -> dict:
    """Stop heating/cooking."""
    try:
        result = _call_action(2, 2)
        return {"ok": result.get("code") == 0}
    except Exception as e:
        return {"ok": False, "error": str(e)}
