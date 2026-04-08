import type { PageResult } from '@/types/api';
import { apiRequest } from '@/services/apiRequest';
import type { AuditLog } from '@/types/audit';

export interface ListAuditLogsParams {
  keyword?: string;
  operator?: string;
  action?: string;
  success?: boolean;
  current?: number;
  pageSize?: number;
}

export async function listAuditLogs(params: ListAuditLogsParams): Promise<PageResult<AuditLog>> {
  return apiRequest<PageResult<AuditLog>>('/api/audit/logs', {
    method: 'GET',
    params,
  });
}

