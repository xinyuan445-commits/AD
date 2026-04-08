export interface AuditLog {
  id: number;
  operator: string;
  action: string;
  target: string;
  beforeState?: string;
  afterState?: string;
  success: boolean;
  message: string;
  createdAt: string;
}

