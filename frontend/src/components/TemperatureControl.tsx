import { Minus, Plus } from "lucide-react";

interface Props {
  value: number;
  onChange: (v: number) => void;
  disabled?: boolean;
}

const MIN = 40;
const MAX = 100;
const STEP = 1;

export function TemperatureControl({ value, onChange, disabled }: Props) {
  const dec = () => onChange(Math.max(MIN, value - STEP));
  const inc = () => onChange(Math.min(MAX, value + STEP));

  return (
    <div className="flex items-center justify-center gap-6">
      <button
        onClick={dec}
        disabled={disabled || value <= MIN}
        className="flex h-12 w-12 items-center justify-center rounded-full bg-card text-text-muted transition hover:bg-card-hover disabled:opacity-30"
      >
        <Minus size={20} />
      </button>
      <div className="flex flex-col items-center">
        <span className="text-3xl font-light text-text">{value}°C</span>
        <span className="text-xs text-text-muted">Target</span>
      </div>
      <button
        onClick={inc}
        disabled={disabled || value >= MAX}
        className="flex h-12 w-12 items-center justify-center rounded-full bg-card text-text-muted transition hover:bg-card-hover disabled:opacity-30"
      >
        <Plus size={20} />
      </button>
    </div>
  );
}
