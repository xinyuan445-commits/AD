from __future__ import annotations

from dataclasses import dataclass

from ldap3.utils.dn import escape_rdn
from ldap3 import MODIFY_REPLACE

from app.core.config import settings
from app.ad.ldap_client import LdapClient
from app.ad.utils import domain_to_base_dn


@dataclass(frozen=True)
class AdUser:
    dn: str
    sAMAccountName: str
    displayName: str
    department: str | None
    mail: str | None
    enabled: bool


def list_users(client: LdapClient, *, keyword: str | None, current: int, page_size: int) -> tuple[list[AdUser], int]:
    conn = client.bind()
    base_dn = settings.ad_base_dn or domain_to_base_dn(settings.ad_domain)
    kw = (keyword or "").strip()
    if kw:
        search_filter = (
            "(&"
            "(objectClass=user)"
            "(|(sAMAccountName=*{kw}*)(displayName=*{kw}*)(mail=*{kw}*))"
            ")"
        ).format(kw=kw)
    else:
        search_filter = "(&(objectClass=user)(sAMAccountName=*))"
    attrs = ["distinguishedName", "sAMAccountName", "displayName", "department", "mail", "userAccountControl"]
    conn.search(search_base=base_dn, search_filter=search_filter, attributes=attrs, size_limit=0)
    entries = conn.entries
    total = len(entries)
    start = max((current - 1) * page_size, 0)
    end = start + page_size
    page = entries[start:end]
    users: list[AdUser] = []
    for e in page:
        dn = str(e.distinguishedName) if "distinguishedName" in e else str(e.entry_dn)
        uac = int(str(e.userAccountControl)) if "userAccountControl" in e else 0
        enabled = (uac & 0x2) == 0
        users.append(
            AdUser(
                dn=dn,
                sAMAccountName=str(e.sAMAccountName) if "sAMAccountName" in e else "",
                displayName=str(e.displayName) if "displayName" in e else "",
                department=str(e.department) if "department" in e else None,
                mail=str(e.mail) if "mail" in e else None,
                enabled=enabled,
            )
        )
    conn.unbind()
    return users, total


def create_user_ldaps(client: LdapClient, *, sAMAccountName: str, displayName: str, password: str, ou_dn: str | None) -> str:
    conn = client.bind_ldaps()
    target_ou = ou_dn or settings.ad_default_ou_dn
    if not target_ou:
        raise ValueError("缺少 ouDn")
    user_dn = f"CN={escape_rdn(displayName)},{target_ou}"
    attrs = {
        "objectClass": ["top", "person", "organizationalPerson", "user"],
        "sAMAccountName": sAMAccountName,
        "displayName": displayName,
        "userPrincipalName": f"{sAMAccountName}@{settings.ad_domain}",
    }
    if not conn.add(user_dn, attributes=attrs):
        raise RuntimeError("创建用户失败")
    if not conn.extend.microsoft.modify_password(user_dn, password):
        raise RuntimeError("设置密码失败")
    conn.modify(user_dn, {"userAccountControl": [(MODIFY_REPLACE, [512])]})
    conn.unbind()
    return user_dn


def set_enabled(client: LdapClient, *, dn: str, enabled: bool) -> None:
    conn = client.bind()
    conn.search(dn, "(objectClass=*)", attributes=["userAccountControl"])
    if not conn.entries:
        raise ValueError("用户不存在")
    uac = int(str(conn.entries[0].userAccountControl))
    if enabled:
        new_uac = uac & ~0x2
    else:
        new_uac = uac | 0x2
    ok = conn.modify(dn, {"userAccountControl": [(MODIFY_REPLACE, [new_uac])]})
    conn.unbind()
    if not ok:
        raise RuntimeError("修改状态失败")


def reset_password_ldaps(client: LdapClient, *, dn: str, new_password: str) -> None:
    conn = client.bind_ldaps()
    ok = conn.extend.microsoft.modify_password(dn, new_password)
    conn.unbind()
    if not ok:
        raise RuntimeError("重置密码失败")

