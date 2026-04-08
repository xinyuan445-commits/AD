import type { PageResult } from '@/types/api';
import { apiRequest } from '@/services/apiRequest';
import type { AdUser } from '@/types/ad';

export interface ListAdUsersParams {
  keyword?: string;
  current?: number;
  pageSize?: number;
}

export async function listAdUsers(params: ListAdUsersParams): Promise<PageResult<AdUser>> {
  return apiRequest<PageResult<AdUser>>('/api/ad/users', {
    method: 'GET',
    params,
  });
}

export interface CreateAdUserBody {
  sAMAccountName: string;
  displayName: string;
  password: string;
  ouDn?: string;
}

export async function createAdUser(body: CreateAdUserBody): Promise<void> {
  return apiRequest<void>('/api/ad/users', {
    method: 'POST',
    data: body,
  });
}

export async function disableAdUser(dn: string): Promise<void> {
  return apiRequest<void>('/api/ad/users/disable', {
    method: 'POST',
    data: { dn },
  });
}

export async function enableAdUser(dn: string): Promise<void> {
  return apiRequest<void>('/api/ad/users/enable', {
    method: 'POST',
    data: { dn },
  });
}

export interface ResetPasswordBody {
  dn: string;
  newPassword: string;
}

export async function resetAdUserPassword(body: ResetPasswordBody): Promise<void> {
  return apiRequest<void>('/api/ad/users/reset-password', {
    method: 'POST',
    data: body,
  });
}
