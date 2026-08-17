import { apiRequest } from "../../../shared/lib/apiClient";
import type { GithubUser, ProfileAnalysis, ProfileScore } from "../types";

export const profileApi = {
  getMe: () => apiRequest<GithubUser>("/profile/me"),
  analyze: () => apiRequest<ProfileAnalysis>("/profile/analyze"),
  getScore: () => apiRequest<ProfileScore>("/profile/score"),
};
