import type { ActionType, ProColumns } from '@ant-design/pro-components';
import {
  ModalForm,
  PageContainer,
  ProFormSelect,
  ProFormSwitch,
  ProFormText,
  ProFormTextArea,
  ProTable,
} from '@ant-design/pro-components';
import { Button, Modal, message } from 'antd';
import { useRef, useState } from 'react';

import type { FsPermission } from '@/types/fs';
import type { SetFsPermissionBody } from '@/services/fsPermission';
import {
  batchSetFsPermission,
  fullSyncFsPermissions,
  getFsLivePermissions,
  getFsPermissions,
  removeFsPermission,
  setFsPermission,
  syncFsPermissions,
} from '@/services/fsPermission';
import { hasPermission } from '@/utils/permission';

interface QueryParams {
  sharePath?: string;
}

export default function FsPermissionsPage() {
  const canWrite = hasPermission('fs.permission.write');
  const canSync = hasPermission('fs.permission.sync');
  const actionRef = useRef<ActionType>();
  const [currentPath, setCurrentPath] = useState<string>('');
  const [setOpen, setSetOpen] = useState(false);
  const [useLive, setUseLive] = useState(false);
  const [batchOpen, setBatchOpen] = useState(false);

  const columns: ProColumns<FsPermission>[] = [
    { title: '路径', dataIndex: 'sharePath', ellipsis: true, search: false },
    { title: '主体', dataIndex: 'identityName', width: 220 },
    { title: '权限', dataIndex: 'rights', width: 200, search: false },
    { title: '类型', dataIndex: 'accessType', width: 90, search: false },
    {
      title: '继承',
      dataIndex: 'isInherited',
      valueType: 'select',
      valueEnum: {
        true: { text: '是', status: 'Default' },
        false: { text: '否', status: 'Processing' },
      },
      width: 90,
      search: false,
    },
    { title: '更新', dataIndex: 'updatedAt', width: 170, search: false },
    {
      title: '操作',
      valueType: 'option',
      width: 120,
      render: (_dom, record) => {
        if (!canWrite) return [];
        return [
          <a
            key="remove"
            onClick={() => {
              Modal.confirm({
                title: '确认移除该主体权限？',
                content: `${record.identityName}`,
                onOk: async () => {
                  await removeFsPermission({ sharePath: record.sharePath, identityName: record.identityName });
                  message.success('已移除');
                  actionRef.current?.reload();
                },
              });
            }}
          >
            移除
          </a>,
        ];
      },
    },
  ];

  return (
    <PageContainer>
      <ProTable<FsPermission, QueryParams>
        actionRef={actionRef}
        rowKey={(r) => `${r.sharePath}::${r.identityName}::${r.rights}::${r.accessType}`}
        columns={columns}
        search={{ labelWidth: 80 }}
        toolBarRender={() => [
          canSync ? (
            <Button
              key="fullSync"
              onClick={async () => {
                const res = await fullSyncFsPermissions();
                if (res.queued) {
                  message.success('已加入全量同步队列');
                }
              }}
            >
              全量同步
            </Button>
          ) : null,
          canSync ? (
            <Button
              key="sync"
              onClick={async () => {
                if (!currentPath) {
                  message.error('请先输入路径并查询');
                  return;
                }
                const res = await syncFsPermissions(currentPath);
                if (res.queued) {
                  message.success('已加入同步队列');
                }
              }}
            >
              同步缓存
            </Button>
          ) : null,
          <Button
            key="toggleLive"
            onClick={() => {
              setUseLive((v) => !v);
              actionRef.current?.reload();
            }}
            disabled={!currentPath}
          >
            {useLive ? '查看缓存' : '实时查询'}
          </Button>,
          canWrite ? (
            <Button key="batch" onClick={() => setBatchOpen(true)} disabled={!currentPath}>
              批量设置
            </Button>
          ) : null,
          canWrite ? (
            <Button key="set" type="primary" onClick={() => setSetOpen(true)} disabled={!currentPath}>
              设置权限
            </Button>
          ) : null,
        ]}
        request={async (params) => {
          const sharePath = typeof params.sharePath === 'string' ? params.sharePath.trim() : '';
          if (!sharePath) {
            setCurrentPath('');
            return { data: [], success: true, total: 0 };
          }
          setCurrentPath(sharePath);
          try {
            const data = useLive ? await getFsLivePermissions(sharePath) : await getFsPermissions(sharePath);
            return { data, success: true, total: data.length };
          } catch {
            return { data: [], success: true, total: 0 };
          }
        }}
        form={{
          syncToUrl: false,
        }}
        pagination={false}
      />

      <ModalForm<SetFsPermissionBody>
        title="设置共享盘权限"
        open={canWrite && setOpen}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setSetOpen(false),
        }}
        initialValues={{
          sharePath: currentPath,
          accessType: 'allow',
          inheritMode: 'folder',
          breakInheritance: false,
        }}
        onFinish={async (values) => {
          await setFsPermission(values);
          message.success('设置成功');
          setSetOpen(false);
          actionRef.current?.reload();
          return true;
        }}
      >
        <ProFormText name="sharePath" label="路径" rules={[{ required: true, message: '请输入路径' }]} />
        <ProFormText name="identityName" label="主体" rules={[{ required: true, message: '请输入账号/组' }]} />
        <ProFormText
          name="rights"
          label="权限"
          placeholder="例如：(F) 或 (M) 或 (RX)"
          rules={[{ required: true, message: '请输入权限' }]}
        />
        <ProFormSelect
          name="accessType"
          label="类型"
          rules={[{ required: true, message: '请选择类型' }]}
          options={[
            { label: '允许', value: 'allow' },
            { label: '拒绝', value: 'deny' },
          ]}
        />
        <ProFormSelect
          name="inheritMode"
          label="继承范围"
          rules={[{ required: true, message: '请选择继承范围' }]}
          options={[
            { label: '文件夹与文件', value: 'folder' },
            { label: '仅文件', value: 'file' },
            { label: '仅当前目录', value: 'this' },
          ]}
        />
        <ProFormSwitch name="breakInheritance" label="断开继承（先备份ACL）" />
      </ModalForm>

      <ModalForm<{
        sharePath: string;
        identities: string;
        rights: string;
        accessType: 'allow' | 'deny';
        inheritMode: 'folder' | 'file' | 'this';
        breakInheritance?: boolean;
      }>
        title="批量设置共享盘权限"
        open={canWrite && batchOpen}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setBatchOpen(false),
        }}
        initialValues={{
          sharePath: currentPath,
          accessType: 'allow',
          inheritMode: 'folder',
          breakInheritance: false,
        }}
        onFinish={async (values) => {
          const ids = values.identities
            .split('\n')
            .map((s) => s.trim())
            .filter(Boolean);
          if (ids.length === 0) {
            message.error('请至少输入一个主体');
            return false;
          }
          await batchSetFsPermission({
            sharePath: values.sharePath,
            breakInheritance: values.breakInheritance,
            items: ids.map((identityName) => ({
              identityName,
              rights: values.rights,
              accessType: values.accessType,
              inheritMode: values.inheritMode,
            })),
          });
          message.success('批量设置成功');
          setBatchOpen(false);
          actionRef.current?.reload();
          return true;
        }}
      >
        <ProFormText name="sharePath" label="路径" rules={[{ required: true, message: '请输入路径' }]} />
        <ProFormTextArea
          name="identities"
          label="主体列表"
          rules={[{ required: true, message: '请输入主体列表' }]}
          fieldProps={{ placeholder: '每行一个，例如：DOMAIN\\User 或 DOMAIN\\Group' }}
        />
        <ProFormText
          name="rights"
          label="权限"
          placeholder="例如：(F) 或 (M) 或 (RX)"
          rules={[{ required: true, message: '请输入权限' }]}
        />
        <ProFormSelect
          name="accessType"
          label="类型"
          rules={[{ required: true, message: '请选择类型' }]}
          options={[
            { label: '允许', value: 'allow' },
            { label: '拒绝', value: 'deny' },
          ]}
        />
        <ProFormSelect
          name="inheritMode"
          label="继承范围"
          rules={[{ required: true, message: '请选择继承范围' }]}
          options={[
            { label: '文件夹', value: 'folder' },
            { label: '文件', value: 'file' },
            { label: '仅当前目录', value: 'this' },
          ]}
        />
        <ProFormSwitch name="breakInheritance" label="断开继承（先备份ACL）" />
      </ModalForm>
    </PageContainer>
  );
}

