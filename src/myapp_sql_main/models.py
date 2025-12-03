"""
MyApp 数据模型

定义用户权限管理系统的Pydantic数据模型
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date


# ==================== 用户模型 ====================

class UserBase(BaseModel):
    """用户基础模型"""
    username: str = Field(..., max_length=50, description="用户名")
    email: Optional[EmailStr] = Field(None, description="邮箱")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    real_name: Optional[str] = Field(None, max_length=50, description="真实姓名")
    gender: Optional[int] = Field(None, ge=1, le=2, description="性别：1男，2女")
    birthday: Optional[date] = Field(None, description="生日")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    status: int = Field(1, ge=0, le=1, description="状态：1正常，0禁用")


class UserCreate(UserBase):
    """用户创建模型"""
    password: str = Field(..., min_length=6, max_length=255, description="密码")


class UserUpdate(BaseModel):
    """用户更新模型"""
    email: Optional[EmailStr] = Field(None, description="邮箱")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    real_name: Optional[str] = Field(None, max_length=50, description="真实姓名")
    gender: Optional[int] = Field(None, ge=1, le=2, description="性别：1男，2女")
    birthday: Optional[date] = Field(None, description="生日")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    status: Optional[int] = Field(None, ge=0, le=1, description="状态：1正常，0禁用")


class User(UserBase):
    """用户响应模型"""
    id: int
    is_deleted: int = Field(0, description="是否删除：0否，1是")
    last_login_time: Optional[datetime] = Field(None, description="最后登录时间")
    last_login_ip: Optional[str] = Field(None, max_length=45, description="最后登录IP")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserWithRoles(User):
    """包含角色信息的用户模型"""
    roles: List['Role'] = Field(default_factory=list, description="用户角色列表")


# ==================== 角色模型 ====================

class RoleBase(BaseModel):
    """角色基础模型"""
    name: str = Field(..., max_length=50, description="角色名称")
    code: str = Field(..., max_length=50, description="角色编码")
    description: Optional[str] = Field(None, max_length=255, description="角色描述")
    status: int = Field(1, ge=0, le=1, description="状态：1启用，0禁用")


class RoleCreate(RoleBase):
    """角色创建模型"""
    pass


class RoleUpdate(BaseModel):
    """角色更新模型"""
    name: Optional[str] = Field(None, max_length=50, description="角色名称")
    code: Optional[str] = Field(None, max_length=50, description="角色编码")
    description: Optional[str] = Field(None, max_length=255, description="角色描述")
    status: Optional[int] = Field(None, ge=0, le=1, description="状态：1启用，0禁用")


class Role(RoleBase):
    """角色响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RoleWithPermissions(Role):
    """包含权限信息的角色模型"""
    permissions: List['Permission'] = Field(default_factory=list, description="角色权限列表")


# ==================== 权限模型 ====================

class PermissionBase(BaseModel):
    """权限基础模型"""
    name: str = Field(..., max_length=50, description="权限名称")
    code: str = Field(..., max_length=100, description="权限编码")
    type: int = Field(1, ge=1, le=3, description="类型：1菜单，2按钮，3接口")
    parent_id: int = Field(0, ge=0, description="父权限ID")
    path: Optional[str] = Field(None, max_length=255, description="权限路径")
    method: Optional[str] = Field(None, max_length=10, description="请求方法")
    description: Optional[str] = Field(None, max_length=255, description="权限描述")
    status: int = Field(1, ge=0, le=1, description="状态：1启用，0禁用")


class PermissionCreate(PermissionBase):
    """权限创建模型"""
    pass


class PermissionUpdate(BaseModel):
    """权限更新模型"""
    name: Optional[str] = Field(None, max_length=50, description="权限名称")
    code: Optional[str] = Field(None, max_length=100, description="权限编码")
    type: Optional[int] = Field(None, ge=1, le=3, description="类型：1菜单，2按钮，3接口")
    parent_id: Optional[int] = Field(None, ge=0, description="父权限ID")
    path: Optional[str] = Field(None, max_length=255, description="权限路径")
    method: Optional[str] = Field(None, max_length=10, description="请求方法")
    description: Optional[str] = Field(None, max_length=255, description="权限描述")
    status: Optional[int] = Field(None, ge=0, le=1, description="状态：1启用，0禁用")


class Permission(PermissionBase):
    """权限响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 关联模型 ====================

class UserRoleBase(BaseModel):
    """用户角色关联基础模型"""
    user_id: int = Field(..., gt=0, description="用户ID")
    role_id: int = Field(..., gt=0, description="角色ID")


class UserRoleCreate(UserRoleBase):
    """用户角色关联创建模型"""
    pass


class UserRole(UserRoleBase):
    """用户角色关联响应模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class RolePermissionBase(BaseModel):
    """角色权限关联基础模型"""
    role_id: int = Field(..., gt=0, description="角色ID")
    permission_id: int = Field(..., gt=0, description="权限ID")


class RolePermissionCreate(RolePermissionBase):
    """角色权限关联创建模型"""
    pass


class RolePermission(RolePermissionBase):
    """角色权限关联响应模型"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 请求/响应模型 ====================

class UserRoleAssignment(BaseModel):
    """用户角色分配请求模型"""
    user_id: int = Field(..., gt=0, description="用户ID")
    role_ids: List[int] = Field(..., min_items=1, description="角色ID列表")


class RolePermissionAssignment(BaseModel):
    """角色权限分配请求模型"""
    role_id: int = Field(..., gt=0, description="角色ID")
    permission_ids: List[int] = Field(..., min_items=1, description="权限ID列表")


class BatchDeleteRequest(BaseModel):
    """批量删除请求模型"""
    ids: List[int] = Field(..., min_items=1, description="ID列表")


# 解决前向引用问题
UserWithRoles.update_forward_refs()
RoleWithPermissions.update_forward_refs()
