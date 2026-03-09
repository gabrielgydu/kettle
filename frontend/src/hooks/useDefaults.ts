import { useState, useCallback } from "react";

const KEY_TEMP = "kettle-default-temp";
const KEY_TIME = "kettle-default-time";
const KEY_BOOST = "kettle-default-boost";

function stored(key: string, fallback: string): string {
  try {
    return localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}

export function useDefaults() {
  const [targetTemp, setTargetTemp] = useState(() =>
    parseInt(stored(KEY_TEMP, "75"), 10),
  );
  const [time, setTime] = useState(() => stored(KEY_TIME, "06:30"));
  const [boost, setBoost] = useState(() => stored(KEY_BOOST, "false") === "true");

  const updateTemp = useCallback((t: number) => {
    setTargetTemp(t);
    localStorage.setItem(KEY_TEMP, String(t));
  }, []);

  const updateTime = useCallback((t: string) => {
    setTime(t);
    localStorage.setItem(KEY_TIME, t);
  }, []);

  const updateBoost = useCallback((b: boolean) => {
    setBoost(b);
    localStorage.setItem(KEY_BOOST, String(b));
  }, []);

  return { targetTemp, time, boost, updateTemp, updateTime, updateBoost };
}
