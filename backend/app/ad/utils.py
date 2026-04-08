from __future__ import annotations


def domain_to_base_dn(domain: str) -> str:
    parts = [p.strip() for p in domain.split(".") if p.strip()]
    return ",".join([f"DC={p}" for p in parts])

