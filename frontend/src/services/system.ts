import { apiRequest } from '@/services/apiRequest';
import type { SysPermission, SysRole, SysUser } from '@/types/system';

export async function listRoles(): Promise<SysRole[]> {
  return apiRequest<SysRole[]>('/api/system/roles', { method: 'GET' });
}

export async function createRole(body: { roleKey: string; roleName: string }): Promise<void> {
  return apiRequest<void>('/api/system/roles', { method: 'POST', data: body });
}

export async function listPermissions(): Promise<SysPermission[]> {
  return apiRequest<SysPermission[]>('/api/system/permissions', { method: 'GET' });
}

export async function getRolePermissions(roleId: number): Promise<string[]> {
  return apiRequest<string[]>(`/api/system/roles/${roleId}/permissions`, { method: 'GET' });
}

export async function setRolePermissions(roleId: number, permissionKeys: string[]): Promise<void> {
  return apiRequest<void>(`/api/system/roles/${roleId}/permissions`, {
    method: 'POST',
    data: { permissionKeys },
  });
}

export async function listUsers(): Promise<SysUser[]> {
  return apiRequest<SysUser[]>('/api/system/users', { method: 'GET' });
}

export async function createUser(body: {
  username: string;
  displayName?: string;
  roleId: number;
  password: string;
}): Promise<void> {
  return apiRequest<void>('/api/system/users', { method: 'POST', data: body });
}

export async function setUserStatus(userId: number, isActive: boolean): Promise<void> {
  return apiRequest<void>(`/api/system/users/${userId}/status`, { method: 'POST', data: { isActive } });
}

export async function setUserRole(userId: number, roleId: number): Promise<void> {
  return apiRequest<void>(`/api/system/users/${userId}/role`, { method: 'POST', data: { roleId } });
}

export async function resetUserPassword(userId: number, password: string): Promise<void> {
  return apiRequest<void>(`/api/system/users/${userId}/reset-password`, { method: 'POST', data: { password } });
}
