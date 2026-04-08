import type { ActionType, ProColumns } from '@ant-design/pro-components';
import { ModalForm, PageContainer, ProFormText, ProTable } from '@ant-design/pro-components';
import { Button, message } from 'antd';
import { useRef, useState } from 'react';

import type { AdGroup } from '@/types/ad';
import { createAdGroup, listAdGroups } from '@/services/adGroup';
import { hasPermission } from '@/utils/permission';

interface CreateGroupFormValues {
  cn: string;
  description?: string;
  ouDn?: string;
}

export default function AdGroupsPage() {
  const canWrite = hasPermission('ad.user.write');
  const actionRef = useRef<ActionType>();
  const [createOpen, setCreateOpen] = useState(false);

  const columns: ProColumns<AdGroup>[] = [
    { title: '组名', dataIndex: 'cn', width: 220 },
    { title: '描述', dataIndex: 'description', ellipsis: true },
    { title: '成员数', dataIndex: 'memberCount', width: 100, search: false },
    {
      title: '操作',
      valueType: 'option',
      width: 120,
      render: () => {
        return [<a key="members">成员</a>];
      },
    },
  ];

  return (
    <PageContainer>
      <ProTable<AdGroup>
        actionRef={actionRef}
        rowKey="dn"
        columns={columns}
        search={{ labelWidth: 80 }}
        toolBarRender={() => [
          canWrite ? (
            <Button key="create" type="primary" onClick={() => setCreateOpen(true)}>
              新建组
            </Button>
          ) : null,
        ]}
        request={async (params) => {
          try {
            const data = await listAdGroups({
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

      <ModalForm<CreateGroupFormValues>
        title="新建AD组"
        open={canWrite && createOpen}
        modalProps={{
          destroyOnClose: true,
          onCancel: () => setCreateOpen(false),
        }}
        onFinish={async (values) => {
          await createAdGroup(values);
          message.success('创建成功');
          setCreateOpen(false);
          actionRef.current?.reload();
          return true;
        }}
      >
        <ProFormText name="cn" label="组名" rules={[{ required: true, message: '请输入组名' }]} />
        <ProFormText name="description" label="描述" />
        <ProFormText name="ouDn" label="OU DN" placeholder="可选，例如：OU=Groups,DC=example,DC=com" />
      </ModalForm>
    </PageContainer>
  );
}

