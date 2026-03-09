const BASE = import.meta.env.VITE_API_URL ?? "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export const api = {
  getStatus: () => request<import("./types").KettleStatus>("/status"),

  heat: (target_temp: number, boost = false) =>
    request<{ ok: boolean; error?: string }>("/heat", {
      method: "POST",
      body: JSON.stringify({ target_temp, boost }),
    }),

  getSchedule: () =>
    request<import("./types").Schedule | null>("/schedule"),

  createSchedule: (target_temp: number, time: string, tomorrow: boolean, boost = false) =>
    request<{ ok: boolean; scheduled_at: string }>("/schedule", {
      method: "POST",
      body: JSON.stringify({ target_temp, time, tomorrow, boost }),
    }),

  deleteSchedule: () =>
    request<{ ok: boolean }>("/schedule", { method: "DELETE" }),

  stop: () =>
    request<{ ok: boolean; error?: string }>("/stop", { method: "POST" }),
};
