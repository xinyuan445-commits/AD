declare module '*.less';
declare module '*.css';

declare module '@umijs/max' {
  import type { History } from 'history';

  export const history: History;

  export type RequestOptions = {
    method?: string;
    params?: unknown;
    data?: unknown;
    headers?: Record<string, string>;
    [key: string]: unknown;
  };

  export function request<T = unknown>(url: string, options?: RequestOptions): Promise<T>;
}
