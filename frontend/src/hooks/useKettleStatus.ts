import { useEffect, useState, useCallback } from "react";
import { api } from "@/api";
import type { KettleStatus } from "@/types";

const POLL_INTERVAL = 5000;

const OFFLINE: KettleStatus = {
  status: "offline",
  current_temp: 0,
  target_temp: 0,
  is_heating: false,
  is_keepwarm: false,
};

export function useKettleStatus() {
  const [status, setStatus] = useState<KettleStatus>(OFFLINE);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const data = await api.getStatus();
      setStatus(data);
    } catch {
      setStatus(OFFLINE);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, POLL_INTERVAL);
    return () => clearInterval(id);
  }, [refresh]);

  return { status, loading, refresh };
}
