import { Flame, CalendarClock, Square } from "lucide-react";

interface Props {
  isHeating: boolean;
  onHeat: () => void;
  onSchedule: () => void;
  onStop: () => void;
  loading?: boolean;
}

export function ActionButtons({
  isHeating,
  onHeat,
  onSchedule,
  onStop,
  loading,
}: Props) {
  return (
    <div className="flex justify-center gap-4">
      {isHeating ? (
        <button
          onClick={onStop}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-danger px-6 py-3 text-white font-medium transition hover:opacity-90 disabled:opacity-50"
        >
          <Square size={18} />
          Stop
        </button>
      ) : (
        <button
          onClick={onHeat}
          disabled={loading}
          className="flex items-center gap-2 rounded-xl bg-accent px-6 py-3 text-white font-medium transition hover:opacity-90 disabled:opacity-50"
        >
          <Flame size={18} />
          Heat Now
        </button>
      )}
      <button
        onClick={onSchedule}
        disabled={loading}
        className="flex items-center gap-2 rounded-xl bg-card border border-border px-6 py-3 text-text font-medium transition hover:bg-card-hover disabled:opacity-50"
      >
        <CalendarClock size={18} />
        Schedule
      </button>
    </div>
  );
}
