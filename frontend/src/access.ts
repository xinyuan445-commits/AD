import type { InitialState } from './app';

export default function access(initialState: InitialState | undefined) {
  const perms = new Set(initialState?.permissions ?? []);
  const can = (key: string) => perms.has(key);
  return {
    canLogin: Boolean(initialState?.currentUser),
    can,
    adUserRead: can('ad.user.read'),
    adUserWrite: can('ad.user.write'),
    auditRead: can('audit.read'),
    fsRead: can('fs.permission.read'),
    fsWrite: can('fs.permission.write'),
    fsSync: can('fs.permission.sync'),
    sysUserRead: can('sys.user.read'),
    sysUserWrite: can('sys.user.write'),
    sysRoleRead: can('sys.role.read'),
    sysRoleWrite: can('sys.role.write'),
    sysPermissionRead: can('sys.permission.read'),
  };
}
