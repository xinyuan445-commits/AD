from __future__ import annotations

from dataclasses import dataclass

from ldap3 import ALL, Connection, Server, Tls

from app.core.config import settings


@dataclass(frozen=True)
class LdapClient:
    server_ip: str
    user: str
    password: str

    def bind(self) -> Connection:
        server = Server(self.server_ip, port=389, get_info=ALL, use_ssl=False)
        conn = Connection(server, user=self.user, password=self.password, auto_bind=True)
        return conn

    def bind_ldaps(self) -> Connection:
        tls = Tls(validate=0)
        server = Server(self.server_ip, port=636, get_info=ALL, use_ssl=True, tls=tls)
        conn = Connection(server, user=self.user, password=self.password, auto_bind=True)
        return conn


def get_ldap_client() -> LdapClient:
    return LdapClient(server_ip=settings.ad_server_ip, user=settings.ad_user, password=settings.ad_password)

