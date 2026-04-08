import type { ActionType, ProColumns } from '@ant-design/pro-components';
import { ModalForm, PageContainer, ProFormText, ProTable } from '@ant-design/pro-components';
import { Button, Modal, Select, message } from 'antd';
import { useEffect, useMemo, useRef, useState } from 'react';

import type { SysPermission, SysRole } from '@/types/system';
import { createRole, getRolePermissions, listPermissions, listRoles, setRolePermissions } from '@/services/system';
import { hasPermission } from '@/utils/permission';

interface CreateRoleFormValues {
  roleKey: string;
  roleName: string;
}

export default function SystemRolesPage() {
  const canWrite = hasPermission('sys.role.write');
  const actionRef = useRef<ActionType>();
  const [createOpen, setCreateOpen] = useState(false);
  const [permOpen, setPermOpen] = useState(false);
  const [currentRole, setCurrentRole] = useState<SysRole | undefined>();
  const [allPermissions, setAllPermissions] = useState<SysPermission[]>([]);
  const [rolePermissionKeys, setRolePermissionKeys] = useState<string[]>([]);

  useEffect(() => {
    listPermissions()
      .then(setAllPermissions)
      .catch(() => setAllPermissions([]));
  }, []);

  const permissionOptions = useMemo(() => {
    return allPermissions.map((p) => ({ label: `${p.PermissionName} (${p.PermissionKey})`, value: p.PermissionKey }));
  }, [allPermissions]);

  const columns: ProColumns<SysRole>[] = [
    { title: '角色Key', dataIndex: 'RoleKey', width: 180 },
    { title: '角色名称', dataIndex: 'RoleName', width: 220 },
    { title: '内置', dataIndex: 'IsBuiltIn', valueType: 'select', valueEnum: { true: { text: '是' }, false: { text: '否' } } },
    { title: '创建时间', dataIndex: 'CreatedAt', search: false, width: 180 },
    {
      title: '操作',
      valueType: 'option',
      width: 120,
      render: (_dom, record) => [
        <a
          key="perms"
          onClick={async () => {
            setCurrentRole(record);
            const keys = await getRolePermissions(record.RoleID);
            setRolePermissionKeys(keys);
            setPermOpen(true);
          }}
        >
          权限
        </a>,
      ],
    },
  ];

  return (
    <PageContainer>
      <ProTable<SysRole>
        actionRef={actionRef}
        rowKey="RoleID"
        columns={columns}
        search={{ labelWidth: 80 }}
        toolBarRender={() => [
          canWrite ? (
            <Button key="create" type="primary" onClick={() => setCreateOpen(true)}>
              新建角色
            </Button>
          ) : null,
        ]}
        request={async () => {
          try {
            const data = await listRoles();
            return { data, success: true, total: data.length };
          } catch {
            return { data: [], success: true, total: 0 };
          }
        }}
        pagination={false}
      />

      <ModalForm<CreateRoleFormValues>
        title="新建角色"
        open={canWrite && createOpen}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setCreateOpen(false),
        }}
        onFinish={async (values) => {
          await createRole(values);
          message.success('创建成功');
          setCreateOpen(false);
          actionRef.current?.reload();
          return true;
        }}
      >
        <ProFormText name="roleKey" label="角色Key" rules={[{ required: true, message: '请输入角色Key' }]} />
        <ProFormText name="roleName" label="角色名称" rules={[{ required: true, message: '请输入角色名称' }]} />
      </ModalForm>

      <Modal
        title={`配置权限${currentRole ? `：${currentRole.RoleName}` : ''}`}
        open={permOpen}
        onCancel={() => setPermOpen(false)}
        onOk={async () => {
          if (!currentRole) return;
          if (!canWrite) return;
          await setRolePermissions(currentRole.RoleID, rolePermissionKeys);
          message.success('保存成功');
          setPermOpen(false);
        }}
        destroyOnClose
      >
        <Select
          mode="multiple"
          style={{ width: '100%' }}
          value={rolePermissionKeys}
          onChange={(v) => setRolePermissionKeys(v)}
          options={permissionOptions}
        />
      </Modal>
    </PageContainer>
  );
}
