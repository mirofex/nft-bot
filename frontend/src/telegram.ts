
export interface TelegramUser {
  id: number;
  first_name: string;
  last_name?: string;
  username?: string;
  language_code?: string;
  is_premium?: boolean;
}

interface TelegramWebApp {
  initData: string;
  initDataUnsafe: {
    user?: TelegramUser;
  };
  ready: () => void;
  expand: () => void;
  colorScheme: "light" | "dark";
}

declare global {
  interface Window {
    Telegram?: {
      WebApp: TelegramWebApp;
    };
  }
}

const webApp = window.Telegram?.WebApp;

export const telegram = {
  get initData(): string {
    return webApp?.initData ?? "";
  },

  get user(): TelegramUser | null {
    return webApp?.initDataUnsafe?.user ?? null;
  },

  get isAvailable(): boolean {
    return Boolean(webApp);
  },
};

export function initializeTelegram(): void {
  if (!webApp) return;

  webApp.ready();
  webApp.expand();
}
