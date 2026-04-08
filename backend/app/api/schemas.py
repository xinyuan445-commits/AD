from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PageResult(BaseModel, Generic[T]):
    items: list[T]
    total: int


class AdUserOut(BaseModel):
    dn: str
    sAMAccountName: str
    displayName: str
    department: str | None = None
    mail: str | None = None
    enabled: bool


class AdGroupOut(BaseModel):
    dn: str
    cn: str
    description: str | None = None
    memberCount: int


class ListUsersQuery(BaseModel):
    keyword: str | None = None
    current: int = Field(default=1, ge=1)
    pageSize: int = Field(default=20, ge=1, le=200)


class CreateAdUserIn(BaseModel):
    sAMAccountName: str = Field(min_length=1, max_length=64)
    displayName: str = Field(min_length=1, max_length=128)
    password: str = Field(min_length=1, max_length=256)
    ouDn: str | None = None


class DnBody(BaseModel):
    dn: str = Field(min_length=1)


class ResetPasswordIn(BaseModel):
    dn: str = Field(min_length=1)
    newPassword: str = Field(min_length=1, max_length=256)


class CreateAdGroupIn(BaseModel):
    cn: str = Field(min_length=1, max_length=256)
    description: str | None = None
    ouDn: str | None = None


class GroupMemberIn(BaseModel):
    groupDn: str = Field(min_length=1)
    memberDn: str = Field(min_length=1)


class AuditLogOut(BaseModel):
    id: int
    operator: str
    action: str
    target: str
    beforeState: str | None = None
    afterState: str | None = None
    success: bool
    message: str
    createdAt: str


class FsPermissionOut(BaseModel):
    sharePath: str
    identityName: str
    rights: str
    accessType: str
    isInherited: bool
    inheritanceFlags: str | None = None
    propagationFlags: str | None = None
    updatedAt: str | None = None


class FsPermissionQuery(BaseModel):
    sharePath: str = Field(min_length=1)


class FsSetPermissionIn(BaseModel):
    sharePath: str = Field(min_length=1)
    identityName: str = Field(min_length=1)
    rights: str = Field(min_length=1)
    accessType: str = Field(default="allow", min_length=1)
    inheritMode: str = Field(min_length=1)
    breakInheritance: bool = False


class FsBatchSetItemIn(BaseModel):
    identityName: str = Field(min_length=1)
    rights: str = Field(min_length=1)
    accessType: str = Field(default="allow", min_length=1)
    inheritMode: str = Field(min_length=1)


class FsBatchSetPermissionIn(BaseModel):
    sharePath: str = Field(min_length=1)
    breakInheritance: bool = False
    items: list[FsBatchSetItemIn] = Field(min_length=1)


class FsSyncIn(BaseModel):
    sharePath: str = Field(min_length=1)


class FsRemovePermissionIn(BaseModel):
    sharePath: str = Field(min_length=1)
    identityName: str = Field(min_length=1)
    breakInheritance: bool = False


class AuthLoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=128)
    password: str = Field(default="", max_length=256)


class AuthLoginOut(BaseModel):
    token: str
    username: str
    displayName: str
    roleId: int


class CurrentUserOut(BaseModel):
    username: str
    displayName: str
    roleId: int

