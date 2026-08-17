export type Job = {
  id: string;
  title: string;
  company: string;
  location: string | null;
  is_remote: boolean;
  employment_type: string | null;
  description: string | null;
  apply_url: string | null;
  posted_at: string | null;
  salary_min: number | null;
  salary_max: number | null;
  salary_currency: string | null;
  required_skills: string[];
  match_score: number | null;
  source: string | null;
};

export type PaginatedJobs = {
  items: Job[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
};
