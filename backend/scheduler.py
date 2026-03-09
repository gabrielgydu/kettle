from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger

import kettle
import booster

JOB_ID = "kettle_heat"

_scheduler = BackgroundScheduler()
_scheduler.start()

_pending: dict | None = None


def schedule(target_temp: int, time_str: str, tomorrow: bool, boost: bool = False) -> dict:
    """Schedule a single heating job. Replaces any existing schedule."""
    cancel()

    hour, minute = map(int, time_str.split(":"))
    now = datetime.now()
    run_at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

    if run_at <= now or tomorrow:
        run_at += timedelta(days=1)

    _scheduler.add_job(
        _run_heat,
        trigger=DateTrigger(run_date=run_at),
        id=JOB_ID,
        args=[target_temp, boost],
        replace_existing=True,
    )

    global _pending
    _pending = {
        "target_temp": target_temp,
        "scheduled_at": run_at.isoformat(),
        "boost": boost,
    }
    return {"ok": True, "scheduled_at": run_at.isoformat()}


def get_schedule() -> dict | None:
    """Return the pending schedule or None."""
    if _pending and _scheduler.get_job(JOB_ID):
        return _pending
    _clear()
    return None


def cancel() -> dict:
    """Cancel the pending schedule."""
    try:
        _scheduler.remove_job(JOB_ID)
    except Exception:
        pass
    _clear()
    return {"ok": True}


def _run_heat(target_temp: int, boost: bool = False):
    """Executed by APScheduler at the scheduled time."""
    if boost:
        booster.controller.start(target_temp)
    else:
        kettle.heat_to(target_temp)
    _clear()


def _clear():
    global _pending
    _pending = None
