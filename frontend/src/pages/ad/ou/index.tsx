import { PageContainer } from '@ant-design/pro-components';
import { Button, Input, Tree } from 'antd';
import type { DataNode } from 'antd/es/tree';
import { useEffect, useMemo, useState } from 'react';

import type { AdOuNode } from '@/types/ad';
import { getOuTree } from '@/services/adOu';

function flatten(nodes: AdOuNode[]): AdOuNode[] {
  const out: AdOuNode[] = [];
  const stack = [...nodes];
  while (stack.length) {
    const n = stack.shift();
    if (!n) continue;
    out.push(n);
    if (n.children?.length) {
      stack.unshift(...n.children);
    }
  }
  return out;
}

export default function AdOuPage() {
  const [tree, setTree] = useState<AdOuNode[]>([]);
  const [loading, setLoading] = useState(false);
  const [keyword, setKeyword] = useState('');
  const [expandedKeys, setExpandedKeys] = useState<string[]>([]);

  const load = async () => {
    setLoading(true);
    try {
      const data = await getOuTree();
      setTree(data);
      setExpandedKeys(flatten(data).map((n) => n.key));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const treeData: DataNode[] = useMemo(() => {
    const kw = keyword.trim().toLowerCase();
    if (!kw) return tree;
    const keep = new Set<string>();
    const all = flatten(tree);
    for (const n of all) {
      if (n.title.toLowerCase().includes(kw)) {
        keep.add(n.key);
      }
    }
    const filter = (nodes: AdOuNode[]): AdOuNode[] => {
      const out: AdOuNode[] = [];
      for (const n of nodes) {
        const children = n.children ? filter(n.children) : undefined;
        if (keep.has(n.key) || (children && children.length)) {
          out.push({ ...n, children });
        }
      }
      return out;
    };
    const filtered = filter(tree);
    setExpandedKeys(flatten(filtered).map((n) => n.key));
    return filtered;
  }, [tree, keyword]);

  return (
    <PageContainer>
      <div style={{ display: 'flex', gap: 12, marginBottom: 12 }}>
        <Input
          placeholder="搜索 OU"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          allowClear
        />
        <Button loading={loading} onClick={load}>
          刷新
        </Button>
      </div>
      <Tree
        treeData={treeData}
        expandedKeys={expandedKeys}
        onExpand={(keys) => setExpandedKeys(keys as string[])}
      />
    </PageContainer>
  );
}
