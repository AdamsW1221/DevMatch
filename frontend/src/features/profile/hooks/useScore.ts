import { useState, useCallback } from "react";
import { profileApi } from "../services/profileApi";
import type { ProfileScore } from "../types";
import type { AsyncState } from "../../../shared/types";

export function useScore(): AsyncState<ProfileScore> & { run: () => void } {
  const [state, setState] = useState<AsyncState<ProfileScore>>({ data: null, loading: false, error: null });

  const run = useCallback(async () => {
    setState({ data: null, loading: true, error: null });
    try {
      const data = await profileApi.getScore();
      setState({ data, loading: false, error: null });
    } catch (e) {
      setState({ data: null, loading: false, error: (e as Error).message });
    }
  }, []);

  return { ...state, run };
}
