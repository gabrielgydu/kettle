interface Props {
  time: string;
  onTimeChange: (t: string) => void;
  disabled?: boolean;
}

export function TimeScheduler({
  time,
  onTimeChange,
  disabled,
}: Props) {
  return (
    <div className="flex items-center justify-center gap-4">
      <input
        type="time"
        value={time}
        onChange={(e) => onTimeChange(e.target.value)}
        disabled={disabled}
        className="rounded-lg border border-border bg-card px-4 py-2 text-text text-lg [color-scheme:dark] disabled:opacity-30"
      />
    </div>
  );
}
