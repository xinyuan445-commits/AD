from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class PasswordHash:
    salt: bytes
    hash: bytes


def hash_password(password: str, *, salt: bytes | None = None, iterations: int = 120_000) -> PasswordHash:
    if salt is None:
        salt = os.urandom(16)
    pwd = password.encode("utf-8")
    digest = hashlib.pbkdf2_hmac("sha256", pwd, salt, iterations, dklen=32)
    return PasswordHash(salt=salt, hash=digest)


def verify_password(password: str, *, salt: bytes, expected_hash: bytes, iterations: int = 120_000) -> bool:
    pwd = password.encode("utf-8")
    digest = hashlib.pbkdf2_hmac("sha256", pwd, salt, iterations, dklen=32)
    return hashlib.compare_digest(digest, expected_hash)

