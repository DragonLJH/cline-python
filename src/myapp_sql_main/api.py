"""
MyApp REST API 接口

提供用户权限管理系统的RESTful API接口
"""

from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
from pydantic import BaseModel

# 导入服务层
from .service import (
    create_user, get_user_by_id, get_user_by_username, get_all_users,
    update_user, delete_user, get_user_with_roles,
    create_role, get_role_by_id, get_all_roles, update_role, delete_role, get_role_with_permissions,
    create_permission, get_permission_by_id, get_all_permissions, update_permission, delete_permission,
    assign_roles_to_user, get_user_roles, remove_user_role,
    assign_permissions_to_role, get_role_permissions, remove_role_permission,
    authenticate_user, update_user_login_info, check_database_connection
)

# 导入模型
from .models import (
    User, UserCreate, UserUpdate, UserWithRoles,
    Role, RoleCreate, RoleUpdate, RoleWithPermissions,
    Permission, PermissionCreate, PermissionUpdate,
    UserRole, RolePermission,
    UserRoleAssignment, RolePermissionAssignment, BatchDeleteRequest
)

# 创建路由器
router = APIRouter(
    prefix="/myapp-api/myapp",
    tags=["myapp"],
    responses={404: {"description": "Not found"}},
)


# ==================== 健康检查 ====================

@router.get("/health", summary="服务健康检查")
async def health_check():
    """检查MyApp服务和数据库连接状态"""
    db_status = check_database_connection()
    return {
        "status": "healthy" if db_status else "unhealthy",
        "database": "connected" if db_status else "disconnected",
        "service": "MyApp 用户权限管理系统"
    }


# ==================== 用户管理接口 ====================

@router.post("/users", response_model=dict, summary="创建用户")
async def create_user_endpoint(user: UserCreate):
    """创建新用户

    - **username**: 用户名（必填，唯一）
    - **password**: 密码（必填，最少6位）
    - **email**: 邮箱（可选）
    - **phone**: 手机号（可选）
    - **nickname**: 昵称（可选）
    - **real_name**: 真实姓名（可选）
    - **gender**: 性别（1男，2女，可选）
    - **birthday**: 生日（可选）
    - **avatar**: 头像URL（可选）
    - **status**: 状态（1正常，0禁用，默认1）
    """
    user_id = create_user(user)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建用户失败"
        )

    return {"id": user_id, "message": "用户创建成功"}


@router.get("/users", response_model=List[User], summary="获取所有用户")
async def get_all_users_endpoint():
    """获取所有用户列表（排除已删除用户）"""
    return get_all_users()


@router.get("/users/{user_id}", response_model=User, summary="获取单个用户")
async def get_user_endpoint(user_id: int):
    """根据用户ID获取用户信息

    - **user_id**: 用户ID
    """
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户ID {user_id} 不存在"
        )
    return user


@router.get("/users/{user_id}/with-roles", response_model=UserWithRoles, summary="获取用户及其角色")
async def get_user_with_roles_endpoint(user_id: int):
    """获取用户及其关联的角色信息

    - **user_id**: 用户ID
    """
    user_with_roles = get_user_with_roles(user_id)
    if not user_with_roles:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户ID {user_id} 不存在"
        )
    return user_with_roles


@router.put("/users/{user_id}", response_model=dict, summary="更新用户信息")
async def update_user_endpoint(user_id: int, user: UserUpdate):
    """更新用户信息

    - **user_id**: 要更新的用户ID
    - 只更新提供的字段
    """
    success = update_user(user_id, user)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户ID {user_id} 不存在或无有效更新字段"
        )
    return {"message": "用户信息更新成功"}


@router.delete("/users/{user_id}", response_model=dict, summary="删除用户")
async def delete_user_endpoint(user_id: int):
    """软删除用户（标记为已删除）

    - **user_id**: 要删除的用户ID
    """
    success = delete_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户ID {user_id} 不存在"
        )
    return {"message": "用户删除成功"}


# ==================== 角色管理接口 ====================

@router.post("/roles", response_model=dict, summary="创建角色")
async def create_role_endpoint(role: RoleCreate):
    """创建新角色

    - **name**: 角色名称（必填，唯一）
    - **code**: 角色编码（必填，唯一）
    - **description**: 角色描述（可选）
    - **status**: 状态（1启用，0禁用，默认1）
    """
    role_id = create_role(role)
    if role_id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建角色失败"
        )

    return {"id": role_id, "message": "角色创建成功"}


@router.get("/roles", response_model=List[Role], summary="获取所有角色")
async def get_all_roles_endpoint():
    """获取所有角色列表"""
    return get_all_roles()


@router.get("/roles/{role_id}", response_model=Role, summary="获取单个角色")
async def get_role_endpoint(role_id: int):
    """根据角色ID获取角色信息

    - **role_id**: 角色ID
    """
    role = get_role_by_id(role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"角色ID {role_id} 不存在"
        )
    return role


@router.get("/roles/{role_id}/with-permissions", response_model=RoleWithPermissions, summary="获取角色及其权限")
async def get_role_with_permissions_endpoint(role_id: int):
    """获取角色及其关联的权限信息

    - **role_id**: 角色ID
    """
    role_with_permissions = get_role_with_permissions(role_id)
    if not role_with_permissions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"角色ID {role_id} 不存在"
        )
    return role_with_permissions


@router.put("/roles/{role_id}", response_model=dict, summary="更新角色信息")
async def update_role_endpoint(role_id: int, role: RoleUpdate):
    """更新角色信息

    - **role_id**: 要更新的角色ID
    - 只更新提供的字段
    """
    success = update_role(role_id, role)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"角色ID {role_id} 不存在或无有效更新字段"
        )
    return {"message": "角色信息更新成功"}


@router.delete("/roles/{role_id}", response_model=dict, summary="删除角色")
async def delete_role_endpoint(role_id: int):
    """删除角色

    - **role_id**: 要删除的角色ID
    """
    success = delete_role(role_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"角色ID {role_id} 不存在"
        )
    return {"message": "角色删除成功"}


# ==================== 权限管理接口 ====================

@router.post("/permissions", response_model=dict, summary="创建权限")
async def create_permission_endpoint(permission: PermissionCreate):
    """创建新权限

    - **name**: 权限名称（必填，唯一）
    - **code**: 权限编码（必填，唯一）
    - **type**: 类型（1菜单，2按钮，3接口）
    - **parent_id**: 父权限ID（默认0）
    - **path**: 权限路径（可选）
    - **method**: 请求方法（可选）
    - **description**: 权限描述（可选）
    - **status**: 状态（1启用，0禁用，默认1）
    """
    permission_id = create_permission(permission)
    if permission_id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建权限失败"
        )

    return {"id": permission_id, "message": "权限创建成功"}


@router.get("/permissions", response_model=List[Permission], summary="获取所有权限")
async def get_all_permissions_endpoint():
    """获取所有权限列表"""
    return get_all_permissions()


@router.get("/permissions/{permission_id}", response_model=Permission, summary="获取单个权限")
async def get_permission_endpoint(permission_id: int):
    """根据权限ID获取权限信息

    - **permission_id**: 权限ID
    """
    permission = get_permission_by_id(permission_id)
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"权限ID {permission_id} 不存在"
        )
    return permission


@router.put("/permissions/{permission_id}", response_model=dict, summary="更新权限信息")
async def update_permission_endpoint(permission_id: int, permission: PermissionUpdate):
    """更新权限信息

    - **permission_id**: 要更新的权限ID
    - 只更新提供的字段
    """
    success = update_permission(permission_id, permission)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"权限ID {permission_id} 不存在或无有效更新字段"
        )
    return {"message": "权限信息更新成功"}


@router.delete("/permissions/{permission_id}", response_model=dict, summary="删除权限")
async def delete_permission_endpoint(permission_id: int):
    """删除权限

    - **permission_id**: 要删除的权限ID
    """
    success = delete_permission(permission_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"权限ID {permission_id} 不存在"
        )
    return {"message": "权限删除成功"}


# ==================== 用户角色关联接口 ====================

@router.post("/user-roles", response_model=dict, summary="为用户分配角色")
async def assign_roles_to_user_endpoint(assignment: UserRoleAssignment):
    """为用户分配角色（替换现有角色）

    - **user_id**: 用户ID
    - **role_ids**: 角色ID列表
    """
    success = assign_roles_to_user(assignment.user_id, assignment.role_ids)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="分配角色失败"
        )
    return {"message": f"为用户 {assignment.user_id} 分配了 {len(assignment.role_ids)} 个角色"}


@router.get("/user-roles/{user_id}", response_model=List[UserRole], summary="获取用户的角色关联")
async def get_user_roles_endpoint(user_id: int):
    """获取用户的角色关联信息

    - **user_id**: 用户ID
    """
    return get_user_roles(user_id)


@router.delete("/user-roles/{user_id}/{role_id}", response_model=dict, summary="移除用户的角色")
async def remove_user_role_endpoint(user_id: int, role_id: int):
    """移除用户的指定角色

    - **user_id**: 用户ID
    - **role_id**: 角色ID
    """
    success = remove_user_role(user_id, role_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户角色关联不存在"
        )
    return {"message": f"已移除用户 {user_id} 的角色 {role_id}"}


# ==================== 角色权限关联接口 ====================

@router.post("/role-permissions", response_model=dict, summary="为角色分配权限")
async def assign_permissions_to_role_endpoint(assignment: RolePermissionAssignment):
    """为角色分配权限（替换现有权限）

    - **role_id**: 角色ID
    - **permission_ids**: 权限ID列表
    """
    success = assign_permissions_to_role(assignment.role_id, assignment.permission_ids)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="分配权限失败"
        )
    return {"message": f"为角色 {assignment.role_id} 分配了 {len(assignment.permission_ids)} 个权限"}


@router.get("/role-permissions/{role_id}", response_model=List[RolePermission], summary="获取角色的权限关联")
async def get_role_permissions_endpoint(role_id: int):
    """获取角色的权限关联信息

    - **role_id**: 角色ID
    """
    return get_role_permissions(role_id)


@router.delete("/role-permissions/{role_id}/{permission_id}", response_model=dict, summary="移除角色的权限")
async def remove_role_permission_endpoint(role_id: int, permission_id: int):
    """移除角色的指定权限

    - **role_id**: 角色ID
    - **permission_id**: 权限ID
    """
    success = remove_role_permission(role_id, permission_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"角色权限关联不存在"
        )
    return {"message": f"已移除角色 {role_id} 的权限 {permission_id}"}


# ==================== 用户认证接口 ====================

@router.post("/auth/login", response_model=dict, summary="用户登录")
async def login_endpoint(username: str, password: str):
    """用户登录认证

    - **username**: 用户名
    - **password**: 密码
    """
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 这里可以生成JWT token，暂时返回用户信息
    return {
        "message": "登录成功",
        "user": user.dict()
    }


# ==================== 批量操作接口 ====================

@router.post("/users/batch-delete", response_model=dict, summary="批量删除用户")
async def batch_delete_users_endpoint(request: BatchDeleteRequest):
    """批量软删除用户

    - **ids**: 用户ID列表
    """
    success_count = 0
    for user_id in request.ids:
        if delete_user(user_id):
            success_count += 1

    return {"message": f"成功删除 {success_count}/{len(request.ids)} 个用户"}


@router.post("/roles/batch-delete", response_model=dict, summary="批量删除角色")
async def batch_delete_roles_endpoint(request: BatchDeleteRequest):
    """批量删除角色

    - **ids**: 角色ID列表
    """
    success_count = 0
    for role_id in request.ids:
        if delete_role(role_id):
            success_count += 1

    return {"message": f"成功删除 {success_count}/{len(request.ids)} 个角色"}


@router.post("/permissions/batch-delete", response_model=dict, summary="批量删除权限")
async def batch_delete_permissions_endpoint(request: BatchDeleteRequest):
    """批量删除权限

    - **ids**: 权限ID列表
    """
    success_count = 0
    for permission_id in request.ids:
        if delete_permission(permission_id):
            success_count += 1

    return {"message": f"成功删除 {success_count}/{len(request.ids)} 个权限"}


# ==================== 统计信息接口 ====================

@router.get("/stats", summary="获取系统统计信息")
async def get_system_stats():
    """获取系统的基本统计信息"""
    try:
        users_count = len(get_all_users())
        roles_count = len(get_all_roles())
        permissions_count = len(get_all_permissions())

        return {
            "users_count": users_count,
            "roles_count": roles_count,
            "permissions_count": permissions_count,
            "timestamp": "2024-01-01T00:00:00Z"  # 这里可以返回实际时间戳
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计信息失败: {str(e)}"
        )


# ==================== API信息接口 ====================

@router.get("/info", summary="API信息")
async def api_info():
    """获取MyApp API的基本信息"""
    return {
        "version": "1.0.0",
        "database": "myapp",
        "description": "MyApp 用户权限管理系统 API",
        "endpoints": [
            "GET /api/myapp/health - 健康检查",
            "POST /api/myapp/users - 创建用户",
            "GET /api/myapp/users - 获取所有用户",
            "GET /api/myapp/users/{id} - 获取单个用户",
            "PUT /api/myapp/users/{id} - 更新用户",
            "DELETE /api/myapp/users/{id} - 删除用户",
            "POST /api/myapp/roles - 创建角色",
            "GET /api/myapp/roles - 获取所有角色",
            "GET /api/myapp/roles/{id} - 获取单个角色",
            "PUT /api/myapp/roles/{id} - 更新角色",
            "DELETE /api/myapp/roles/{id} - 删除角色",
            "POST /api/myapp/permissions - 创建权限",
            "GET /api/myapp/permissions - 获取所有权限",
            "GET /api/myapp/permissions/{id} - 获取单个权限",
            "PUT /api/myapp/permissions/{id} - 更新权限",
            "DELETE /api/myapp/permissions/{id} - 删除权限",
            "POST /api/myapp/user-roles - 为用户分配角色",
            "GET /api/myapp/user-roles/{user_id} - 获取用户角色",
            "DELETE /api/myapp/user-roles/{user_id}/{role_id} - 移除用户角色",
            "POST /api/myapp/role-permissions - 为角色分配权限",
            "GET /api/myapp/role-permissions/{role_id} - 获取角色权限",
            "DELETE /api/myapp/role-permissions/{role_id}/{permission_id} - 移除角色权限",
            "POST /api/myapp/auth/login - 用户登录",
            "GET /api/myapp/stats - 系统统计",
            "GET /api/myapp/info - API信息"
        ]
    }
