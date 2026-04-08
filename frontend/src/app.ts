import { history } from '@umijs/max';
import { message } from 'antd';

import { setPermissions } from '@/utils/permission';

export interface CurrentUser {
  username: string;
  displayName: string;
  roleId: number;
}

export interface InitialState {
  currentUser?: CurrentUser;
  permissions?: string[];
}

const TOKEN_KEY = 'admc_token';
const USER_KEY = 'admc_user';

export async function getInitialState(): Promise<InitialState> {
  const token = localStorage.getItem(TOKEN_KEY);
  if (!token) {
    return {};
  }
  try {
    const meResp = await fetch('/api/auth/me', { headers: { Authorization: `Bearer ${token}` } });
    if (!meResp.ok) {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
      return {};
    }
    const meJson = (await meResp.json()) as { code: number; data: CurrentUser };
    const permResp = await fetch('/api/auth/permissions', { headers: { Authorization: `Bearer ${token}` } });
    if (!permResp.ok) {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
      return {};
    }
    const permJson = (await permResp.json()) as { code: number; data: string[] };
    localStorage.setItem(USER_KEY, JSON.stringify(meJson.data));
    setPermissions(permJson.data);
    return { currentUser: meJson.data, permissions: permJson.data };
  } catch {
    return {};
  }
}

export const layout = ({ initialState }: { initialState?: InitialState }) => {
  return {
    avatarProps: initialState?.currentUser
      ? {
          title: initialState.currentUser.displayName,
        }
      : undefined,
    onPageChange: () => {
      const { location } = history;
      if (location.pathname !== '/login' && !initialState?.currentUser) {
        history.push('/login');
      }
    },
  };
};

export const request = {
  timeout: 30000,
  requestInterceptors: [
    (url: string, options: Record<string, unknown> & { headers?: Record<string, string> }) => {
      const token = localStorage.getItem(TOKEN_KEY);
      const headers: Record<string, string> = { ...(options.headers ?? {}) };
      if (token) {
        headers.Authorization = `Bearer ${token}`;
      }
      return {
        url,
        options: { ...options, headers },
      };
    },
  ],
  errorConfig: {
    errorHandler: (error: { response?: Response }) => {
      const response = error.response;
      if (response) {
        message.error(`请求失败（HTTP ${response.status}）`);
      } else {
        message.error('请求失败，请检查网络或服务是否可用');
      }
      throw error;
    },
  },
};
