export type AsyncState<T> = {
  data: T | null;
  loading: boolean;
  error: string | null;
};

export type ApiError = {
  error: string;
  status_code: number;
};
