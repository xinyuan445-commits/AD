from __future__ import annotations

from dataclasses import dataclass

from ldap3 import MODIFY_ADD, MODIFY_DELETE
from ldap3.utils.dn import escape_rdn

from app.ad.ldap_client import LdapClient
from app.ad.utils import domain_to_base_dn
from app.core.config import settings


@dataclass(frozen=True)
class AdGroup:
    dn: str
    cn: str
    description: str | None
    member_count: int


def list_groups(
    client: LdapClient,
    *,
    keyword: str | None,
    current: int,
    page_size: int,
) -> tuple[list[AdGroup], int]:
    conn = client.bind()
    base_dn = settings.ad_base_dn or domain_to_base_dn(settings.ad_domain)
    kw = (keyword or "").strip()
    if kw:
        search_filter = "(&(objectClass=group)(|(cn=*{kw}*)(name=*{kw}*)(description=*{kw}*)))".format(kw=kw)
    else:
        search_filter = "(&(objectClass=group)(cn=*))"
    attrs = ["distinguishedName", "cn", "description", "member"]
    conn.search(search_base=base_dn, search_filter=search_filter, attributes=attrs, size_limit=0)
    entries = conn.entries
    total = len(entries)
    start = max((current - 1) * page_size, 0)
    end = start + page_size
    page = entries[start:end]
    groups: list[AdGroup] = []
    for e in page:
        dn = str(e.distinguishedName) if "distinguishedName" in e else str(e.entry_dn)
        members = e.member if "member" in e else []
        member_count = len(members)
        groups.append(
            AdGroup(
                dn=dn,
                cn=str(e.cn) if "cn" in e else "",
                description=str(e.description) if "description" in e else None,
                member_count=member_count,
            )
        )
    conn.unbind()
    return groups, total


def create_group_ldaps(client: LdapClient, *, cn: str, description: str | None, ou_dn: str | None) -> str:
    conn = client.bind_ldaps()
    target_ou = ou_dn or settings.ad_default_group_ou_dn or settings.ad_default_ou_dn
    if not target_ou:
        raise ValueError("缺少 ouDn")
    group_dn = f"CN={escape_rdn(cn)},{target_ou}"
    attrs = {
        "objectClass": ["top", "group"],
        "cn": cn,
        "sAMAccountName": cn,
    }
    if description:
        attrs["description"] = description
    if not conn.add(group_dn, attributes=attrs):
        raise RuntimeError("创建组失败")
    conn.unbind()
    return group_dn


def add_member_ldaps(client: LdapClient, *, group_dn: str, member_dn: str) -> None:
    conn = client.bind_ldaps()
    ok = conn.modify(group_dn, {"member": [(MODIFY_ADD, [member_dn])]})
    conn.unbind()
    if not ok:
        raise RuntimeError("添加成员失败")


def remove_member_ldaps(client: LdapClient, *, group_dn: str, member_dn: str) -> None:
    conn = client.bind_ldaps()
    ok = conn.modify(group_dn, {"member": [(MODIFY_DELETE, [member_dn])]})
    conn.unbind()
    if not ok:
        raise RuntimeError("移除成员失败")

