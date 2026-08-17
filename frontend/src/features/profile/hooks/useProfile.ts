import { useState, useEffect, useCallback } from "react";
import { profileApi } from "../services/profileApi";
import type { GithubUser } from "../types";
import type { AsyncState } from "../../../shared/types";

export function useProfile(): AsyncState<GithubUser> & { refetch: () => void } {
  const [state, setState] = useState<AsyncState<GithubUser>>({ data: null, loading: true, error: null });

  const fetch = useCallback(async () => {
    setState({ data: null, loading: true, error: null });
    try {
      const data = await profileApi.getMe();
      setState({ data, loading: false, error: null });
    } catch (e) {
      setState({ data: null, loading: false, error: (e as Error).message });
    }
  }, []);

  useEffect(() => { fetch(); }, [fetch]);
  return { ...state, refetch: fetch };
}
