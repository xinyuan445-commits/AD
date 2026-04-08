import type { PageResult } from '@/types/api';
import { apiRequest } from '@/services/apiRequest';
import type { AdGroup } from '@/types/ad';

export interface ListAdGroupsParams {
  keyword?: string;
  current?: number;
  pageSize?: number;
}

export async function listAdGroups(params: ListAdGroupsParams): Promise<PageResult<AdGroup>> {
  return apiRequest<PageResult<AdGroup>>('/api/ad/groups', {
    method: 'GET',
    params,
  });
}

export interface CreateAdGroupBody {
  cn: string;
  description?: string;
  ouDn?: string;
}

export async function createAdGroup(body: CreateAdGroupBody): Promise<void> {
  return apiRequest<void>('/api/ad/groups', {
    method: 'POST',
    data: body,
  });
}

export interface GroupMemberBody {
  groupDn: string;
  memberDn: string;
}

export async function addGroupMember(body: GroupMemberBody): Promise<void> {
  return apiRequest<void>('/api/ad/groups/members/add', {
    method: 'POST',
    data: body,
  });
}

export async function removeGroupMember(body: GroupMemberBody): Promise<void> {
  return apiRequest<void>('/api/ad/groups/members/remove', {
    method: 'POST',
    data: body,
  });
}

