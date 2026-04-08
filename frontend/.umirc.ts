export default {
  antd: {},
  access: {},
  model: {},
  initialState: {},
  request: {},
  layout: {
    title: 'AD & 文件服务器权限管理中心',
  },
  routes: [
    { path: '/login', component: '@/pages/login' },
    { path: '/', redirect: '/ad/users' },
    {
      path: '/ad/users',
      name: 'AD用户管理',
      component: '@/pages/ad/users',
      access: 'adUserRead',
    },
    {
      path: '/ad/groups',
      name: 'AD组管理',
      component: '@/pages/ad/groups',
      access: 'adUserRead',
    },
    {
      path: '/ad/ou',
      name: 'OU树',
      component: '@/pages/ad/ou',
      access: 'adUserRead',
    },
    {
      path: '/audit/logs',
      name: '审计日志',
      component: '@/pages/audit/logs',
      access: 'auditRead',
    },
    {
      path: '/fs/permissions',
      name: '共享盘权限',
      component: '@/pages/fs/permissions',
      access: 'fsRead',
    },
    {
      path: '/system/users',
      name: '系统用户',
      component: '@/pages/system/users',
      access: 'sysUserRead',
    },
    {
      path: '/system/roles',
      name: '角色权限',
      component: '@/pages/system/roles',
      access: 'sysRoleRead',
    },
  ],
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
  npmClient: 'npm',
};
