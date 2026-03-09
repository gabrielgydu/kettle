import logging
import threading

import kettle

log = logging.getLogger(__name__)

BOOST_POLL = 3
MAINTAIN_POLL = 5
APPROACH_OFFSET = 10
HYSTERESIS = 3
MAX_FAILURES = 5


class BoostController:
    def __init__(self):
        self._lock = threading.Lock()
        self._cancel = threading.Event()
        self._thread: threading.Thread | None = None
        self._phase = "idle"
        self._target = 0

    @property
    def phase(self) -> str:
        return self._phase

    @property
    def target(self) -> int:
        return self._target

    def start(self, target_temp: int) -> dict:
        self.cancel()
        self._cancel = threading.Event()
        self._target = target_temp
        self._phase = "boosting"
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return {"ok": True}

    def cancel(self):
        self._cancel.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=10)
        self._phase = "idle"
        self._target = 0

    def _run(self):
        try:
            self._boost()
            if self._cancelled():
                return
            self._approach()
            if self._cancelled():
                return
            if self._target != 75:
                self._maintain()
        except Exception:
            log.exception("Boost loop error")
        finally:
            self._phase = "idle"

    def _boost(self):
        """Full-power boil until within APPROACH_OFFSET of target."""
        self._phase = "boosting"
        res = kettle.start_boil()
        if not res.get("ok"):
            log.error("Failed to start boil: %s", res)
            return

        threshold = self._target - APPROACH_OFFSET
        failures = 0
        while not self._cancelled():
            self._cancel.wait(BOOST_POLL)
            if self._cancelled():
                return
            st = kettle.status()
            if st.get("status") == "offline":
                failures += 1
                if failures >= MAX_FAILURES:
                    log.error("Too many status failures during boost, aborting")
                    return
                continue
            failures = 0
            temp = st.get("current_temp", 0)
            if temp >= threshold:
                return

    def _approach(self):
        """Switch to keep-warm and let hardware approach target."""
        self._phase = "approaching"
        kettle.stop()
        self._cancel.wait(1)
        if self._cancelled():
            return
        kettle.start_keepwarm()

        if self._target == 75:
            # Hardware handles 75°C natively — just monitor until idle or cancelled
            failures = 0
            while not self._cancelled():
                self._cancel.wait(MAINTAIN_POLL)
                if self._cancelled():
                    return
                st = kettle.status()
                if st.get("status") == "offline":
                    failures += 1
                    if failures >= MAX_FAILURES:
                        log.error("Too many status failures during approach, aborting")
                        return
                    continue
                failures = 0
                if not st.get("is_heating") and not st.get("is_keepwarm"):
                    return

    def _maintain(self):
        """Software thermostat for non-75°C targets."""
        self._phase = "maintaining"
        heating = True
        failures = 0
        while not self._cancelled():
            self._cancel.wait(MAINTAIN_POLL)
            if self._cancelled():
                return
            st = kettle.status()
            if st.get("status") == "offline":
                failures += 1
                if failures >= MAX_FAILURES:
                    log.error("Too many status failures during maintain, aborting")
                    return
                continue
            failures = 0
            temp = st.get("current_temp", 0)
            if heating and temp >= self._target:
                kettle.stop()
                heating = False
            elif not heating and temp < self._target - HYSTERESIS:
                kettle.start_keepwarm()
                heating = True

    def _cancelled(self) -> bool:
        return self._cancel.is_set()


controller = BoostController()
