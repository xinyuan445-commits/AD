import type { ActionType, ProColumns } from '@ant-design/pro-components';
import { ModalForm, PageContainer, ProFormSelect, ProFormSwitch, ProFormText, ProTable } from '@ant-design/pro-components';
import { Button, Input, Modal, Select, message } from 'antd';
import { useEffect, useMemo, useRef, useState } from 'react';

import type { SysRole, SysUser } from '@/types/system';
import { createUser, listRoles, listUsers, resetUserPassword, setUserRole, setUserStatus } from '@/services/system';
import { hasPermission } from '@/utils/permission';

interface CreateUserFormValues {
  username: string;
  displayName?: string;
  roleId: number;
  password: string;
}

export default function SystemUsersPage() {
  const canWrite = hasPermission('sys.user.write');
  const actionRef = useRef<ActionType>();
  const [roles, setRoles] = useState<SysRole[]>([]);
  const [createOpen, setCreateOpen] = useState(false);

  useEffect(() => {
    listRoles()
      .then(setRoles)
      .catch(() => setRoles([]));
  }, []);

  const roleOptions = useMemo(() => roles.map((r) => ({ label: r.RoleName, value: r.RoleID })), [roles]);

  const columns: ProColumns<SysUser>[] = [
    { title: '账号', dataIndex: 'Username', width: 160 },
    { title: '姓名', dataIndex: 'DisplayName', width: 160 },
    { title: '角色', dataIndex: 'RoleName', width: 160, search: false },
    {
      title: '启用',
      dataIndex: 'IsActive',
      valueType: 'select',
      valueEnum: { true: { text: '是', status: 'Success' }, false: { text: '否', status: 'Default' } },
      width: 90,
      search: false,
    },
    { title: '创建时间', dataIndex: 'CreatedAt', width: 180, search: false },
    {
      title: '操作',
      valueType: 'option',
      width: 200,
      render: (_dom, record) => [
        canWrite ? (
          <a
            key="toggle"
            onClick={() => {
              Modal.confirm({
                title: record.IsActive ? '确认禁用该用户？' : '确认启用该用户？',
                content: record.Username,
                onOk: async () => {
                  await setUserStatus(record.UserID, !record.IsActive);
                  message.success('已更新');
                  actionRef.current?.reload();
                },
              });
            }}
          >
            {record.IsActive ? '禁用' : '启用'}
          </a>
        ) : null,
        canWrite ? (
          <a
            key="role"
            onClick={() => {
              let roleId = record.RoleID;
              Modal.confirm({
                title: '调整角色',
                content: (
                  <Select
                    style={{ width: '100%' }}
                    defaultValue={record.RoleID}
                    options={roleOptions}
                    onChange={(v) => {
                      roleId = v;
                    }}
                  />
                ),
                onOk: async () => {
                  await setUserRole(record.UserID, roleId);
                  message.success('已更新');
                  actionRef.current?.reload();
                },
              });
            }}
          >
            改角色
          </a>
        ) : null,
        canWrite ? (
          <a
            key="pwd"
            onClick={() => {
              let pwd = '';
              Modal.confirm({
                title: '重置密码',
                content: (
                  <Input.Password
                    placeholder="请输入新密码"
                    onChange={(e) => {
                      pwd = e.target.value;
                    }}
                  />
                ),
                onOk: async () => {
                  await resetUserPassword(record.UserID, pwd);
                  message.success('已更新');
                },
              });
            }}
          >
            重置密码
          </a>
        ) : null,
      ],
    },
  ];

  return (
    <PageContainer>
      <ProTable<SysUser>
        actionRef={actionRef}
        rowKey="UserID"
        columns={columns}
        search={{ labelWidth: 80 }}
        toolBarRender={() => [
          canWrite ? (
            <Button key="create" type="primary" onClick={() => setCreateOpen(true)}>
              新建用户
            </Button>
          ) : null,
        ]}
        request={async () => {
          try {
            const data = await listUsers();
            return { data, success: true, total: data.length };
          } catch {
            return { data: [], success: true, total: 0 };
          }
        }}
        pagination={false}
      />

      <ModalForm<CreateUserFormValues>
        title="新建系统用户"
        open={canWrite && createOpen}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setCreateOpen(false),
        }}
        initialValues={{
          roleId: roles[0]?.RoleID,
          isActive: true,
        }}
        onFinish={async (values) => {
          await createUser(values);
          message.success('创建成功');
          setCreateOpen(false);
          actionRef.current?.reload();
          return true;
        }}
      >
        <ProFormText name="username" label="账号" rules={[{ required: true, message: '请输入账号' }]} />
        <ProFormText name="displayName" label="姓名" />
        <ProFormSelect name="roleId" label="角色" options={roleOptions} rules={[{ required: true, message: '请选择角色' }]} />
        <ProFormText
          name="password"
          label="初始密码"
          fieldProps={{ type: 'password' }}
          rules={[{ required: true, message: '请输入初始密码' }]}
        />
        <ProFormSwitch name="isActive" label="启用" disabled />
      </ModalForm>
    </PageContainer>
  );
}
