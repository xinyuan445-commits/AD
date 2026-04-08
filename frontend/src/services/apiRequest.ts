import { request } from '@umijs/max';
import { message } from 'antd';

import type { ApiResponse } from '@/types/api';

type RequestOptions = Parameters<typeof request>[1];

export async function apiRequest<T>(
  url: string,
  options?: RequestOptions,
): Promise<T> {
  const res = await request<ApiResponse<T>>(url, options);
  if (res.code !== 200) {
    message.error(res.message || '操作失败');
    throw new Error(res.message || '操作失败');
  }
  return res.data;
}
