import { motion } from "motion/react";
import { X, CalendarClock } from "lucide-react";
import type { Schedule } from "@/types";

interface Props {
  schedule: Schedule;
  onCancel: () => void;
}

function formatScheduledTime(iso: string): string {
  const d = new Date(iso);
  const time = d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  const isToday = new Date().toDateString() === d.toDateString();
  const isTomorrow =
    new Date(Date.now() + 86400000).toDateString() === d.toDateString();
  const day = isToday ? "Today" : isTomorrow ? "Tomorrow" : d.toLocaleDateString();
  return `${day} at ${time}`;
}

export function ScheduleCard({ schedule, onCancel }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 12 }}
      className="mx-auto w-full max-w-xs rounded-xl border border-border bg-card p-4"
    >
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-2">
          <CalendarClock size={16} className="text-accent" />
          <span className="text-sm font-medium text-text">Scheduled</span>
        </div>
        <button
          onClick={onCancel}
          className="rounded-lg p-1 text-text-muted transition hover:bg-card-hover hover:text-text"
        >
          <X size={16} />
        </button>
      </div>
      <div className="mt-2 text-sm text-text-muted">
        {schedule.boost ? "Boost heat" : "Heat"} to {schedule.target_temp}°C
      </div>
      <div className="text-sm text-text-muted">
        {formatScheduledTime(schedule.scheduled_at)}
      </div>
    </motion.div>
  );
}
