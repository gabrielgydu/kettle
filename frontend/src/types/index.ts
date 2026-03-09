export interface KettleStatus {
  status: "idle" | "heating" | "keep-warm" | "offline" | "done" | "error";
  current_temp: number;
  target_temp: number;
  is_heating: boolean;
  is_keepwarm: boolean;
  boost_phase?: "idle" | "boosting" | "approaching" | "maintaining";
  boost_target?: number;
  error?: string;
}

export interface Schedule {
  target_temp: number;
  scheduled_at: string;
  boost?: boolean;
}
