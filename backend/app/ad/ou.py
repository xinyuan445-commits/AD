from __future__ import annotations

from dataclasses import dataclass

from app.ad.ldap_client import LdapClient
from app.ad.utils import domain_to_base_dn
from app.core.config import settings


@dataclass(frozen=True)
class AdOu:
    dn: str
    name: str
    parent_dn: str | None


def _parent_dn(dn: str) -> str | None:
    parts = dn.split(",", 1)
    if len(parts) != 2:
        return None
    return parts[1]


def list_ous(client: LdapClient) -> list[AdOu]:
    conn = client.bind()
    base_dn = settings.ad_base_dn or domain_to_base_dn(settings.ad_domain)
    search_filter = "(|(objectClass=organizationalUnit)(objectClass=container))"
    attrs = ["distinguishedName", "ou", "cn", "name"]
    conn.search(search_base=base_dn, search_filter=search_filter, attributes=attrs, size_limit=0)
    ous: list[AdOu] = []
    for e in conn.entries:
        dn = str(e.distinguishedName) if "distinguishedName" in e else str(e.entry_dn)
        if "ou" in e and str(e.ou):
            name = str(e.ou)
        elif "name" in e and str(e.name):
            name = str(e.name)
        elif "cn" in e and str(e.cn):
            name = str(e.cn)
        else:
            name = dn
        ous.append(AdOu(dn=dn, name=name, parent_dn=_parent_dn(dn)))
    conn.unbind()
    return ous


def build_ou_tree(ous: list[AdOu]) -> list[dict]:
    by_parent: dict[str | None, list[AdOu]] = {}
    for ou in ous:
        by_parent.setdefault(ou.parent_dn, []).append(ou)
    for k in list(by_parent.keys()):
        by_parent[k].sort(key=lambda x: x.name.lower())

    def to_node(ou: AdOu) -> dict:
        children = [to_node(c) for c in by_parent.get(ou.dn, [])]
        return {"title": ou.name, "value": ou.dn, "key": ou.dn, "children": children}

    base_dn = settings.ad_base_dn or domain_to_base_dn(settings.ad_domain)
    roots = by_parent.get(base_dn, [])
    if roots:
        return [to_node(r) for r in roots]
    candidates = by_parent.get(None, [])
    return [to_node(r) for r in candidates]

