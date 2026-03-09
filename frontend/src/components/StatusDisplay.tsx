import { motion } from "motion/react";
import { WifiOff } from "lucide-react";
import type { KettleStatus } from "@/types";

interface Props {
  status: KettleStatus;
  loading: boolean;
}

function isBoosting(status: KettleStatus): boolean {
  return !!status.boost_phase && status.boost_phase !== "idle";
}

function isActive(status: KettleStatus): boolean {
  return status.is_heating || status.is_keepwarm || isBoosting(status);
}

function ringColor(status: KettleStatus): string {
  if (status.status === "offline") return "border-border";
  if (status.is_keepwarm) return "border-accent-cool";
  if (status.is_heating) return "border-accent";
  if (status.current_temp >= status.target_temp && status.target_temp > 0)
    return "border-success";
  return "border-border";
}

function boostLabel(phase: string, target: number): string {
  if (phase === "boosting") return "Boost Heating";
  if (phase === "approaching") return "Approaching";
  if (phase === "maintaining") return `Maintaining ${target}°C`;
  return "";
}

function statusLabel(status: KettleStatus): string {
  if (status.status === "offline") return "Offline";
  if (status.boost_phase && status.boost_phase !== "idle")
    return boostLabel(status.boost_phase, status.boost_target ?? 0);
  if (status.is_heating) return "Heating";
  if (status.status === "keep-warm") return "Keep Warm";
  return "Idle";
}

function bgGlow(status: KettleStatus): string {
  if (status.is_heating) return "shadow-[0_0_60px_rgba(249,115,22,0.15)]";
  if (status.status === "keep-warm")
    return "shadow-[0_0_60px_rgba(59,130,246,0.15)]";
  return "";
}

export function StatusDisplay({ status, loading }: Props) {
  return (
    <div className="flex flex-col items-center gap-3 pt-8">
      <div className="relative">
        {isActive(status) && (
          <div
            className={`absolute inset-0 rounded-full border-4 ${status.is_keepwarm ? "border-accent-cool" : "border-accent"} animate-pulse-ring`}
          />
        )}
        <motion.div
          className={`relative flex h-40 w-40 flex-col items-center justify-center rounded-full border-4 ${ringColor(status)} ${bgGlow(status)} bg-card`}
          animate={{ scale: loading ? 0.95 : 1 }}
          transition={{ duration: 0.3 }}
        >
          {status.status === "offline" ? (
            <>
              <WifiOff size={48} className="text-border mb-2" />
              <span className="text-sm text-text-muted">Offline</span>
            </>
          ) : (
            <>
              <motion.span
                className="text-4xl font-light text-text"
                key={status.current_temp}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
              >
                {status.current_temp}°
              </motion.span>
              <span className="text-sm text-text-muted">{statusLabel(status)}</span>
            </>
          )}
        </motion.div>
      </div>
      {isActive(status) && (
        <span className="text-sm text-text-muted">
          Target: {isBoosting(status) ? status.boost_target : status.target_temp}°C
        </span>
      )}
    </div>
  );
}
