import type {
  Approval,
  Chore,
  DevUser,
  NewChore,
  PrizeRule,
  Progress,
  TodayChore,
  User,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const STORAGE_KEY = "chore-app-user-id";

export function getStoredUserId(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(STORAGE_KEY);
}

export function setStoredUserId(id: string | null): void {
  if (id) window.localStorage.setItem(STORAGE_KEY, id);
  else window.localStorage.removeItem(STORAGE_KEY);
}

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export function errorMessage(e: unknown): string {
  return e instanceof Error ? e.message : "Something went wrong";
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const userId = getStoredUserId();
  // DEV ONLY: becomes an Authorization: Bearer <Cognito JWT> header later.
  if (userId) headers["X-User-Id"] = userId;

  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: "no-store",
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
      else if (Array.isArray(data.detail)) {
        detail = data.detail.map((d: { msg: string }) => d.msg).join("; ");
      }
    } catch {
      // response had no JSON body; keep statusText
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  devUsers: () => request<DevUser[]>("GET", "/dev/users"),
  me: () => request<User>("GET", "/me"),

  kidChores: (kidId: string) => request<TodayChore[]>("GET", `/kids/${kidId}/chores`),
  kidProgress: (kidId: string) => request<Progress>("GET", `/kids/${kidId}/progress`),
  complete: (instanceId: string) =>
    request<unknown>("POST", `/instances/${instanceId}/complete`),

  kids: () => request<User[]>("GET", "/kids"),
  chores: () => request<Chore[]>("GET", "/chores"),
  createChore: (body: NewChore) => request<Chore>("POST", "/chores", body),
  generate: () => request<{ date: string; created: number }>("POST", "/generate"),

  approvals: () => request<Approval[]>("GET", "/approvals"),
  approve: (instanceId: string) =>
    request<unknown>("POST", `/instances/${instanceId}/approve`),
  reject: (instanceId: string) =>
    request<unknown>("POST", `/instances/${instanceId}/reject`),

  prizeRules: () => request<PrizeRule[]>("GET", "/prize-rules"),
  createPrizeRule: (body: { required_points: number; prize: string }) =>
    request<PrizeRule>("POST", "/prize-rules", body),
};