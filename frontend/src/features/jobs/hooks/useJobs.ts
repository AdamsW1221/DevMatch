import { useState, useCallback } from "react";
import { jobsApi } from "../services/jobsApi";
import type { Job, PaginatedJobs } from "../types";
import type { AsyncState } from "../../../shared/types";

export function useJobs() {
  const [state, setState] = useState<AsyncState<Job[]>>({ data: null, loading: false, error: null });
  const [pagination, setPagination] = useState({
    page: 1,
    pageSize: 12,
    total: 0,
    totalPages: 1,
  });
  const [lastQuery, setLastQuery] = useState<{ mode: "matches" | "search"; query?: string; location?: string }>({
    mode: "matches",
    location: "remote",
  });

  const fetchMatches = useCallback(async (location = "remote", page = 1, pageSize = 12) => {
    setState((prev) => ({ ...prev, loading: true, error: null }));
    setLastQuery({ mode: "matches", location });
    try {
      const res: PaginatedJobs = await jobsApi.getMatches(location, page, pageSize);
      setState({ data: res.items, loading: false, error: null });
      setPagination({
        page: res.page,
        pageSize: res.page_size,
        total: res.total,
        totalPages: res.total_pages,
      });
    } catch (e) {
      setState({ data: null, loading: false, error: (e as Error).message });
    }
  }, []);

  const search = useCallback(async (q: string, location = "remote", page = 1, pageSize = 12) => {
    setState((prev) => ({ ...prev, loading: true, error: null }));
    setLastQuery({ mode: "search", query: q, location });
    try {
      const res: PaginatedJobs = await jobsApi.search(q, location, page, pageSize);
      setState({ data: res.items, loading: false, error: null });
      setPagination({
        page: res.page,
        pageSize: res.page_size,
        total: res.total,
        totalPages: res.total_pages,
      });
    } catch (e) {
      setState({ data: null, loading: false, error: (e as Error).message });
    }
  }, []);

  const goToPage = useCallback(
    (newPage: number) => {
      if (newPage < 1 || newPage > pagination.totalPages || newPage === pagination.page) return;
      if (lastQuery.mode === "matches") {
        fetchMatches(lastQuery.location, newPage, pagination.pageSize);
      } else {
        search(lastQuery.query || "", lastQuery.location, newPage, pagination.pageSize);
      }
    },
    [lastQuery, pagination, fetchMatches, search]
  );

  return {
    ...state,
    pagination,
    fetchMatches,
    search,
    goToPage,
  };
}
