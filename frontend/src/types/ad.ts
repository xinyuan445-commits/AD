export interface AdUser {
  dn: string;
  sAMAccountName: string;
  displayName: string;
  department?: string;
  mail?: string;
  enabled: boolean;
}

export interface AdGroup {
  dn: string;
  cn: string;
  description?: string;
  memberCount: number;
}

export interface AdOuNode {
  title: string;
  value: string;
  key: string;
  children?: AdOuNode[];
}

