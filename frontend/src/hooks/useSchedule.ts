import { useEffect, useState, useCallback } from "react";
import { api } from "@/api";
import type { Schedule } from "@/types";

export function useSchedule() {
  const [schedule, setSchedule] = useState<Schedule | null>(null);

  const refresh = useCallback(async () => {
    try {
      const data = await api.getSchedule();
      setSchedule(data);
    } catch {
      setSchedule(null);
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 10000);
    return () => clearInterval(id);
  }, [refresh]);

  const create = async (targetTemp: number, time: string, tomorrow: boolean, boost = false) => {
    const res = await api.createSchedule(targetTemp, time, tomorrow, boost);
    await refresh();
    return res;
  };

  const cancel = async () => {
    await api.deleteSchedule();
    setSchedule(null);
  };

  return { schedule, create, cancel, refresh };
}
