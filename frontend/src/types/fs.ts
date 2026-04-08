export interface FsPermission {
  sharePath: string;
  identityName: string;
  rights: string;
  accessType: string;
  isInherited: boolean;
  inheritanceFlags?: string;
  propagationFlags?: string;
  updatedAt?: string;
}

