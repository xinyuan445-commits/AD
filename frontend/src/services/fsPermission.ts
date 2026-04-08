import { apiRequest } from '@/services/apiRequest';
import type { FsPermission } from '@/types/fs';

export async function getFsPermissions(sharePath: string): Promise<FsPermission[]> {
  return apiRequest<FsPermission[]>('/api/fs/permissions', {
    method: 'GET',
    params: { sharePath },
  });
}

export async function getFsLivePermissions(sharePath: string): Promise<FsPermission[]> {
  return apiRequest<FsPermission[]>('/api/fs/permissions/live', {
    method: 'GET',
    params: { sharePath },
  });
}

export interface SetFsPermissionBody {
  sharePath: string;
  identityName: string;
  rights: string;
  accessType: 'allow' | 'deny';
  inheritMode: 'folder' | 'file' | 'this';
  breakInheritance?: boolean;
}

export async function setFsPermission(body: SetFsPermissionBody): Promise<void> {
  return apiRequest<void>('/api/fs/permissions/set', {
    method: 'POST',
    data: body,
  });
}

export async function removeFsPermission(body: {
  sharePath: string;
  identityName: string;
  breakInheritance?: boolean;
}): Promise<void> {
  return apiRequest<void>('/api/fs/permissions/remove', {
    method: 'POST',
    data: body,
  });
}

export async function batchSetFsPermission(body: {
  sharePath: string;
  breakInheritance?: boolean;
  items: Array<{
    identityName: string;
    rights: string;
    accessType: 'allow' | 'deny';
    inheritMode: 'folder' | 'file' | 'this';
  }>;
}): Promise<void> {
  return apiRequest<void>('/api/fs/permissions/batch_set', {
    method: 'POST',
    data: body,
  });
}

export async function syncFsPermissions(sharePath: string): Promise<{ queued: boolean }> {
  return apiRequest<{ queued: boolean }>('/api/fs/permissions/sync', {
    method: 'POST',
    params: { sharePath },
  });
}

export async function fullSyncFsPermissions(): Promise<{ queued: boolean }> {
  return apiRequest<{ queued: boolean }>('/api/fs/sync/full', {
    method: 'POST',
  });
}

