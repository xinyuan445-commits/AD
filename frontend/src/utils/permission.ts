export const PERMISSIONS_KEY = 'amc_permissions';

export function getPermissions(): string[] {
  const raw = localStorage.getItem(PERMISSIONS_KEY);
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw) as unknown;
    if (!Array.isArray(parsed)) return [];
    return parsed.filter((x): x is string => typeof x === 'string');
  } catch {
    return [];
  }
}

export function setPermissions(perms: string[]): void {
  localStorage.setItem(PERMISSIONS_KEY, JSON.stringify(perms));
}

export function hasPermission(key: string): boolean {
  return getPermissions().includes(key);
}

