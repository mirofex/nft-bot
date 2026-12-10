import { telegram } from "./telegram";

const API_URL = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  if (!telegram.initData) {
    throw new ApiError("Открой GIFTVERSE через Telegram", 401);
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

export interface UserProfile {
  telegram_id: number;
  username: string | null;
  first_name: string;
  display_name: string;
  balance: {
    coins: number;
    gems: number;
  };
  level: number;
  experience: number;
}

export interface Mission {
  id: string;
  title: string;
  type: string;
  progress: number;
  target: number;
  status: string;
  progress_percent: number;
  reward: {
    coins: number;
    gems: number;
    experience: number;
  };
  expires_at: string | null;
}

export const api = {
  getMyProfile: () =>
    request<UserProfile>("/api/profile/me"),

  getMissions: async (): Promise<Mission[]> => {
    const data = await request<{ missions: Mission[] }>(
      "/api/gift-hunt/missions"
    );
    return data.missions;
  },

  claimMission: (missionId: string) =>
    request<{
      success: boolean;
      reward: Record<string, unknown>;
    }>(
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


