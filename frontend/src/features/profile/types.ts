export type ActivityLevel = "low" | "medium" | "high" | "very_high";
export type CodeLanguage = "english" | "spanish" | "mixed" | "unknown";
export type ArchitecturePattern =
  | "mvc" | "clean_architecture" | "hexagonal" | "feature_based"
  | "layered" | "monolithic" | "microservices" | "unknown";

export type LanguageStats = {
  primary: string;
  distribution: Record<string, number>;
  total_bytes: number;
};

export type TechnologyStack = {
  frameworks: string[];
  libraries: string[];
  databases: string[];
  cloud_tools: string[];
  testing_tools: string[];
  devops_tools: string[];
};

export type ActivityStats = {
  total_contributions_last_year: number;
  average_commits_per_week: number;
  longest_streak_days: number;
  active_days_last_year: number;
  level: ActivityLevel;
};

export type CodeQualitySignals = {
  has_readme: boolean;
  has_tests: boolean;
  has_ci_cd: boolean;
  has_linting_config: boolean;
  has_conventional_commits: boolean;
  average_commit_message_length: number;
  descriptive_naming_score: number;
};

export type ProfileAnalysis = {
  github_login: string;
  languages: LanguageStats;
  technologies: TechnologyStack;
  architecture_patterns: ArchitecturePattern[];
  activity: ActivityStats;
  code_quality: CodeQualitySignals;
  code_language: CodeLanguage;
  top_repos: string[];
  total_repos_analyzed: number;
};

export type ScoreDimension = {
  score: number;
  weight: number;
  label: string;
  breakdown: Record<string, string>;
};

export type ProfileScore = {
  overall: number;
  languages: ScoreDimension;
  activity: ScoreDimension;
  code_quality: ScoreDimension;
  technology_breadth: ScoreDimension;
  architecture: ScoreDimension;
  code_language: ScoreDimension;
  seniority_label: string;
  recommended_roles: string[];
  search_keywords: string[];
};

export type GithubUser = {
  login: string;
  avatar_url: string;
  name: string | null;
  bio: string | null;
  public_repos: number;
  followers: number;
  following: number;
};
