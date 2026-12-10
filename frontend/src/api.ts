
import { telegram } from "./telegram";

const API_URL = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  if (!telegram.initData) {
    throw new ApiError(
      "Открой GIFTVERSE через Telegram",
      401
    );
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Telegram-Init-Data": telegram.initData,
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new ApiError(
      data?.detail || "Ошибка сервера",
      response.status
    );
  }

  return data as T;
}

export interface Mission {
  id: string;
  title: string;
  mission_id: string;
  mission_type: string;
  progress: number;
  target: number;
  status: string;
  reward_coins: number;
  reward_gems: number;
  reward_experience: number;
}

export const api = {
  getMissions: () =>
    request<Mission[]>("/api/gift-hunt/missions"),

  claimMission: (missionId: string) =>
    request<Record<string, unknown>>(
      `/api/gift-hunt/missions/${encodeURIComponent(missionId)}/claim`,
      { method: "POST" }
    ),

  getMyLeague: (mode: "quick" | "tactical" = "quick") =>
    request<Record<string, unknown>>(
      `/api/gift-league/me?mode=${mode}`
    ),

  getLeaderboard: (
    mode: "quick" | "tactical" = "quick",
    limit = 20,
    offset = 0
  ) =>
    request<Record<string, unknown>[]>(
      `/api/gift-league/leaderboard?mode=${mode}&limit=${limit}&offset=${offset}`
    ),
};
