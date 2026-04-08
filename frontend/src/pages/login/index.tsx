import { LockOutlined, UserOutlined } from '@ant-design/icons';
import { LoginForm, ProFormText } from '@ant-design/pro-components';
import { history } from '@umijs/max';

import { login, myPermissions } from '@/services/auth';
import { setPermissions } from '@/utils/permission';

interface LoginFormValues {
  username: string;
  password: string;
}

const TOKEN_KEY = 'admc_token';
const USER_KEY = 'admc_user';

export default function LoginPage() {
  return (
    <div style={{ height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <LoginForm<LoginFormValues>
        title="AD & 文件服务器权限管理中心"
        subTitle="登录"
        onFinish={async (values) => {
          const res = await login({ username: values.username, password: values.password });
          localStorage.setItem(TOKEN_KEY, res.token);
          localStorage.setItem(USER_KEY, JSON.stringify({ username: res.username, displayName: res.displayName }));
          const perms = await myPermissions();
          setPermissions(perms);
          window.location.href = '/ad/users';
          return true;
        }}
      >
        <ProFormText
          name="username"
          fieldProps={{
            size: 'large',
            prefix: <UserOutlined />,
          }}
          placeholder="域账号"
          rules={[{ required: true, message: '请输入账号' }]}
        />
        <ProFormText.Password
          name="password"
          fieldProps={{
            size: 'large',
            prefix: <LockOutlined />,
          }}
          placeholder="密码"
          rules={[{ required: true, message: '请输入密码' }]}
        />
      </LoginForm>
    </div>
  );
}
