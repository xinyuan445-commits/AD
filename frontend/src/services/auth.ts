import { apiRequest } from '@/services/apiRequest';

export interface LoginBody {
  username: string;
  password: string;
}

export interface LoginResult {
  token: string;
  username: string;
  displayName: string;
  roleId: number;
}

export async function login(body: LoginBody): Promise<LoginResult> {
  return apiRequest<LoginResult>('/api/auth/login', {
    method: 'POST',
    data: body,
  });
}

export interface MeResult {
  username: string;
  displayName: string;
  roleId: number;
}

export async function me(): Promise<MeResult> {
  return apiRequest<MeResult>('/api/auth/me', { method: 'GET' });
}

export async function myPermissions(): Promise<string[]> {
  return apiRequest<string[]>('/api/auth/permissions', { method: 'GET' });
}

