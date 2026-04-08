import { apiRequest } from '@/services/apiRequest';

import type { AdOuNode } from '@/types/ad';

export async function getOuTree(): Promise<AdOuNode[]> {
  return apiRequest<AdOuNode[]>('/api/ad/ou/tree', { method: 'GET' });
}
