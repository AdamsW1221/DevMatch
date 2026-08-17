import { apiRequest } from "../../../shared/lib/apiClient";
import type { PaginatedJobs } from "../types";

export const jobsApi = {
  getMatches: (location = "remote", page = 1, pageSize = 12) =>
    apiRequest<PaginatedJobs>(
      `/jobs/matches?location=${encodeURIComponent(location)}&page=${page}&page_size=${pageSize}`
    ),

  search: (q: string, location = "remote", page = 1, pageSize = 12) =>
    apiRequest<PaginatedJobs>(
      `/jobs/search?q=${encodeURIComponent(q)}&location=${encodeURIComponent(location)}&page=${page}&page_size=${pageSize}`
    ),
};
