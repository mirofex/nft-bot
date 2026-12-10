
import { useCallback, useEffect, useState } from "react";
import { api, type Mission } from "./api";

export function useMissions() {
  const [missions, setMissions] = useState<Mission[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      setError("");
      const data = await api.getMissions();
      setMissions(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Не удалось загрузить задания"
      );
    } finally {
      setLoading(false);
    }
  }, []);

  const claim = useCallback(async (missionId: string) => {
    try {
      setError("");
      await api.claimMission(missionId);
      await refresh();
      return true;
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Не удалось получить награду"
      );
      return false;
    }
  }, [refresh]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return { missions, loading, error, refresh, claim };
}
