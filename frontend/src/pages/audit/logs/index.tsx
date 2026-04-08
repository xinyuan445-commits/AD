import type { ActionType, ProColumns } from '@ant-design/pro-components';
import { PageContainer, ProTable } from '@ant-design/pro-components';
import { useRef } from 'react';

import type { AuditLog } from '@/types/audit';
import { listAuditLogs } from '@/services/auditLog';

export default function AuditLogsPage() {
  const actionRef = useRef<ActionType>();

  const columns: ProColumns<AuditLog>[] = [
    { title: '时间', dataIndex: 'createdAt', width: 180, search: false },
    { title: '操作人', dataIndex: 'operator', width: 140 },
    { title: '动作', dataIndex: 'action', width: 160 },
    { title: '目标', dataIndex: 'target', ellipsis: true },
    {
      title: '结果',
      dataIndex: 'success',
      valueType: 'select',
      valueEnum: {
        true: { text: '成功', status: 'Success' },
        false: { text: '失败', status: 'Error' },
      },
      width: 90,
    },
    { title: '信息', dataIndex: 'message', ellipsis: true, search: false },
  ];

  return (
    <PageContainer>
      <ProTable<AuditLog>
        actionRef={actionRef}
        rowKey="id"
        columns={columns}
        search={{ labelWidth: 80 }}
        request={async (params) => {
          try {
            const data = await listAuditLogs({
              keyword: typeof params.keyword === 'string' ? params.keyword : undefined,
              operator: typeof params.operator === 'string' ? params.operator : undefined,
              action: typeof params.action === 'string' ? params.action : undefined,
              success: typeof params.success === 'boolean' ? params.success : undefined,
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
    </PageContainer>
  );
}

