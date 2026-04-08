import type { ActionType, ProColumns } from '@ant-design/pro-components';
import { ModalForm, PageContainer, ProFormText, ProFormTreeSelect, ProTable } from '@ant-design/pro-components';
import { Button, Modal, message } from 'antd';
import { useRef, useState } from 'react';

import type { AdUser } from '@/types/ad';
import {
  createAdUser,
  disableAdUser,
  enableAdUser,
  listAdUsers,
  resetAdUserPassword,
} from '@/services/adUser';
import { getOuTree } from '@/services/adOu';
import { hasPermission } from '@/utils/permission';

interface CreateUserFormValues {
  sAMAccountName: string;
  displayName: string;
  password: string;
  ouDn?: string;
}

interface ResetPasswordFormValues {
  newPassword: string;
}

export default function AdUsersPage() {
  const canWrite = hasPermission('ad.user.write');
  const actionRef = useRef<ActionType>();
  const [createOpen, setCreateOpen] = useState(false);
  const [resetDn, setResetDn] = useState<string | undefined>(undefined);

  const columns: ProColumns<AdUser>[] = [
    { title: '账号', dataIndex: 'sAMAccountName', width: 140 },
    { title: '姓名', dataIndex: 'displayName', width: 160 },
    { title: '部门', dataIndex: 'department', width: 180 },
    { title: '邮箱', dataIndex: 'mail', width: 220 },
    {
      title: '状态',
      dataIndex: 'enabled',
      valueType: 'select',
      valueEnum: {
        true: { text: '启用', status: 'Success' },
        false: { text: '禁用', status: 'Default' },
      },
      width: 100,
    },
    {
      title: '操作',
      valueType: 'option',
      width: 220,
      render: (_, record) => {
        const toggleLabel = record.enabled ? '禁用' : '启用';
        return [
          canWrite ? (
            <a
              key="reset"
              onClick={() => {
                setResetDn(record.dn);
              }}
            >
              重置密码
            </a>
          ) : null,
          canWrite ? (
            <a
              key="toggle"
              onClick={() => {
                Modal.confirm({
                  title: `确认${toggleLabel}该用户？`,
                  content: `${record.displayName}（${record.sAMAccountName}）`,
                  onOk: async () => {
                    if (record.enabled) {
                      await disableAdUser(record.dn);
                    } else {
                      await enableAdUser(record.dn);
                    }
                    message.success('操作成功');
                    actionRef.current?.reload();
                  },
                });
              }}
            >
              {toggleLabel}
            </a>
          ) : null,
        ];
      },
    },
  ];

  return (
    <PageContainer>
      <ProTable<AdUser>
        actionRef={actionRef}
        rowKey="dn"
        columns={columns}
        search={{ labelWidth: 80 }}
        toolBarRender={() => [
          canWrite ? (
            <Button key="create" type="primary" onClick={() => setCreateOpen(true)}>
              新建用户
            </Button>
          ) : null,
        ]}
        request={async (params) => {
          try {
            const data = await listAdUsers({
              keyword: typeof params.keyword === 'string' ? params.keyword : undefined,
              current: params.current,
              pageSize: params.pageSize,
            });
            return {
              data: data.items,
              success: true,
              total: data.total,
            };
          } catch {
            return {
              data: [],
              success: true,
              total: 0,
            };
          }
        }}
      />

      <ModalForm<CreateUserFormValues>
        title="新建AD用户"
        open={createOpen}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setCreateOpen(false),
        }}
        initialValues={{
          ouDn: undefined,
        }}
        onFinish={async (values) => {
          await createAdUser(values);
          message.success('创建成功');
          setCreateOpen(false);
          actionRef.current?.reload();
          return true;
        }}
      >
        <ProFormText
          name="sAMAccountName"
          label="账号"
          rules={[{ required: true, message: '请输入账号' }]}
        />
        <ProFormText
          name="displayName"
          label="姓名"
          rules={[{ required: true, message: '请输入姓名' }]}
        />
        <ProFormText.Password
          name="password"
          label="初始密码"
          rules={[{ required: true, message: '请输入初始密码' }]}
        />
        <ProFormTreeSelect
          name="ouDn"
          label="OU"
          fieldProps={{
            showSearch: true,
            treeDefaultExpandAll: false,
            placeholder: '请选择OU（可选，不选则用默认OU）',
          }}
          request={async () => getOuTree()}
        />
      </ModalForm>

      <ModalForm<ResetPasswordFormValues>
        title="重置密码"
        open={canWrite && Boolean(resetDn)}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setResetDn(undefined),
        }}
        onFinish={async (values) => {
          if (!resetDn) {
            return false;
          }
          await resetAdUserPassword({ dn: resetDn, newPassword: values.newPassword });
          message.success('重置成功');
          setResetDn(undefined);
          return true;
        }}
      >
        <ProFormText.Password
          name="newPassword"
          label="新密码"
          rules={[{ required: true, message: '请输入新密码' }]}
        />
      </ModalForm>
    </PageContainer>
  );
}
