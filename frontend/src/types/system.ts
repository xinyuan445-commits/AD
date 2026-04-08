export interface SysRole {
  RoleID: number;
  RoleKey: string;
  RoleName: string;
  IsBuiltIn: boolean;
  CreatedAt: string;
}

export interface SysPermission {
  PermissionID: number;
  PermissionKey: string;
  PermissionName: string;
  CreatedAt: string;
}

export interface SysUser {
  UserID: number;
  Username: string;
  DisplayName: string;
  RoleID: number;
  RoleName: string;
  IsActive: boolean;
  CreatedAt: string;
}

