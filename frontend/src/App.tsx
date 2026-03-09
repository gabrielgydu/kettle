import { useState, useCallback } from "react";
import { AnimatePresence } from "motion/react";
import { api } from "@/api";
import { useKettleStatus } from "@/hooks/useKettleStatus";
import { useSchedule } from "@/hooks/useSchedule";
import { useDefaults } from "@/hooks/useDefaults";
import { StatusDisplay } from "@/components/StatusDisplay";
import { TemperatureControl } from "@/components/TemperatureControl";
import { TimeScheduler } from "@/components/TimeScheduler";
import { ActionButtons } from "@/components/ActionButtons";
import { ScheduleCard } from "@/components/ScheduleCard";
import { Toast } from "@/components/Toast";

export function App() {
  const { status, loading, refresh } = useKettleStatus();
  const { schedule, create, cancel } = useSchedule();
  const { targetTemp, time, boost, updateTemp, updateTime, updateBoost } = useDefaults();
  const [toast, setToast] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const handleHeat = useCallback(async () => {
    setBusy(true);
    try {
      const res = await api.heat(targetTemp, boost);
      if (!res.ok) throw new Error(res.error);
      setToast(boost ? `Boost heating to ${targetTemp}°C` : `Heating to ${targetTemp}°C`);
      setTimeout(refresh, 1000);
    } catch {
      setToast("Failed to start heating");
    } finally {
      setBusy(false);
    }
  }, [targetTemp, boost, refresh]);

  const handleStop = useCallback(async () => {
    setBusy(true);
    try {
      const res = await api.stop();
      if (!res.ok) throw new Error(res.error);
      setToast("Stopped");
      setTimeout(refresh, 1000);
    } catch {
      setToast("Failed to stop");
    } finally {
      setBusy(false);
    }
  }, [refresh]);

  const handleSchedule = useCallback(async () => {
    setBusy(true);
    try {
      await create(targetTemp, time, false, boost);
      setToast(`Scheduled for ${time}`);
    } catch {
      setToast("Failed to schedule");
    } finally {
      setBusy(false);
    }
  }, [targetTemp, time, boost, create]);

  const handleCancelSchedule = useCallback(async () => {
    try {
      await cancel();
      setToast("Schedule cancelled");
    } catch {
      setToast("Failed to cancel");
    }
  }, [cancel]);

  const isBoosting = !!status.boost_phase && status.boost_phase !== "idle";
  const isActive = status.is_heating || status.is_keepwarm || isBoosting;

  return (
    <div className="mx-auto flex min-h-dvh max-w-md flex-col gap-8 px-4 pb-8">
      <StatusDisplay status={status} loading={loading} />

      <TemperatureControl
        value={targetTemp}
        onChange={updateTemp}
      />

      <TimeScheduler
        time={time}
        onTimeChange={updateTime}
      />

      <label className="mx-auto flex items-center gap-2 select-none">
        <input
          type="checkbox"
          checked={boost}
          onChange={(e) => updateBoost(e.target.checked)}
          className="h-4 w-4 rounded accent-accent"
        />
        <span className="text-sm text-text-muted">Boost</span>
      </label>

      <ActionButtons
        isHeating={isActive}
        onHeat={handleHeat}
        onSchedule={handleSchedule}
        onStop={handleStop}
        loading={busy}
      />

      <AnimatePresence>
        {schedule && (
          <ScheduleCard schedule={schedule} onCancel={handleCancelSchedule} />
        )}
      </AnimatePresence>

      <Toast message={toast} onClose={() => setToast(null)} />
    </div>
  );
}
