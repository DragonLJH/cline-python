"""
MyApp 数据库服务层

提供用户权限管理系统的数据库操作服务
"""

import hashlib
from typing import List, Optional, Dict, Any
from mysql.connector import pooling, Error
import sys
import os
# 添加上级目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from config import get_myapp_database_config

# 导入模型
from .models import (
    User, UserCreate, UserUpdate,
    Role, RoleCreate, RoleUpdate,
    Permission, PermissionCreate, PermissionUpdate,
    UserRole, UserRoleCreate,
    RolePermission, RolePermissionCreate,
    UserWithRoles, RoleWithPermissions
)


# ==================== 数据库连接池 ====================

_connection_pool = None

def get_connection_pool():
    """获取数据库连接池"""
    global _connection_pool
    if _connection_pool is None:
        try:
            db_config = get_myapp_database_config()
            pool_config = db_config.copy()
            pool_name = pool_config.pop('pool_name')
            pool_size = pool_config.pop('pool_size')

            _connection_pool = pooling.MySQLConnectionPool(
                pool_name=pool_name,
                pool_size=pool_size,
                **pool_config
            )
            print("✓ MyApp 数据库连接池创建成功")
        except Error as e:
            print(f"✗ 创建 MyApp 连接池失败: {e}")
            raise
    return _connection_pool


def check_database_connection() -> bool:
    """检查数据库连接"""
    try:
        pool = get_connection_pool()
        connection = pool.get_connection()
        connection.close()
        return True
    except Error:
        return False


# ==================== 工具函数 ====================

def _hash_password(password: str) -> str:
    """密码加密"""
    return hashlib.md5(password.encode()).hexdigest()


def _get_connection():
    """获取数据库连接"""
    pool = get_connection_pool()
    return pool.get_connection()


def _execute_query(query: str, params: tuple = None, fetch: bool = True) -> Optional[List[Dict[str, Any]]]:
    """执行查询"""
    connection = None
    cursor = None
    try:
        connection = _get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetch:
            result = cursor.fetchall()
            return result
        else:
            connection.commit()
            return None
    except Error as e:
        if connection:
            connection.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def _execute_insert(query: str, params: tuple = None) -> int:
    """执行插入并返回ID"""
    connection = None
    cursor = None
    try:
        connection = _get_connection()
        cursor = connection.cursor()
        cursor.execute(query, params or ())
        connection.commit()
        return cursor.lastrowid
    except Error as e:
        if connection:
            connection.rollback()
        raise e
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ==================== 用户服务 ====================

def create_user(user_data: UserCreate) -> Optional[int]:
    """创建用户"""
    query = """
        INSERT INTO users (username, password, email, phone, nickname, real_name,
                          gender, birthday, avatar, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        user_data.username,
        _hash_password(user_data.password),
        user_data.email,
        user_data.phone,
        user_data.nickname,
        user_data.real_name,
        user_data.gender,
        user_data.birthday,
        user_data.avatar,
        user_data.status
    )
    try:
        return _execute_insert(query, params)
    except Error as e:
        print(f"创建用户失败: {e}")
        return None


def get_user_by_id(user_id: int) -> Optional[User]:
    """根据ID获取用户"""
    query = """
        SELECT id, username, email, phone, nickname, real_name, gender, birthday,
               avatar, status, is_deleted, last_login_time, last_login_ip,
               created_at, updated_at
        FROM users WHERE id = %s AND is_deleted = 0
    """
    result = _execute_query(query, (user_id,))
    if result and len(result) > 0:
        return User(**result[0])
    return None


def get_user_by_username(username: str) -> Optional[User]:
    """根据用户名获取用户"""
    query = """
        SELECT id, username, email, phone, nickname, real_name, gender, birthday,
               avatar, status, is_deleted, last_login_time, last_login_ip,
               created_at, updated_at
        FROM users WHERE username = %s AND is_deleted = 0
    """
    result = _execute_query(query, (username,))
    if result and len(result) > 0:
        return User(**result[0])
    return None


def get_all_users() -> List[User]:
    """获取所有用户"""
    query = """
        SELECT id, username, email, phone, nickname, real_name, gender, birthday,
               avatar, status, is_deleted, last_login_time, last_login_ip,
               created_at, updated_at
        FROM users WHERE is_deleted = 0 ORDER BY created_at DESC
    """
    result = _execute_query(query)
    return [User(**row) for row in result] if result else []


def update_user(user_id: int, user_data: UserUpdate) -> bool:
    """更新用户"""
    # 构建动态更新语句
    update_fields = []
    params = []

    for field, value in user_data.dict(exclude_unset=True).items():
        if value is not None:
            update_fields.append(f"{field} = %s")
            params.append(value)

    if not update_fields:
        return False

    query = f"UPDATE users SET {', '.join(update_fields)}, updated_at = NOW() WHERE id = %s AND is_deleted = 0"
    params.append(user_id)

    try:
        _execute_query(query, tuple(params), fetch=False)
        return True
    except Error as e:
        print(f"更新用户失败: {e}")
        return False


def delete_user(user_id: int) -> bool:
    """软删除用户"""
    query = "UPDATE users SET is_deleted = 1, updated_at = NOW() WHERE id = %s"
    try:
        _execute_query(query, (user_id,), fetch=False)
        return True
    except Error as e:
        print(f"删除用户失败: {e}")
        return False


def get_user_with_roles(user_id: int) -> Optional[UserWithRoles]:
    """获取用户及其角色信息"""
    user = get_user_by_id(user_id)
    if not user:
        return None

    # 获取用户的角色
    query = """
        SELECT r.id, r.name, r.code, r.description, r.status, r.created_at, r.updated_at
        FROM roles r
        INNER JOIN user_roles ur ON r.id = ur.role_id
        WHERE ur.user_id = %s AND r.status = 1
    """
    roles_result = _execute_query(query, (user_id,))
    roles = [Role(**row) for row in roles_result] if roles_result else []

    # 创建包含角色的用户对象
    user_dict = user.dict()
    user_dict['roles'] = roles
    return UserWithRoles(**user_dict)


# ==================== 角色服务 ====================

def create_role(role_data: RoleCreate) -> Optional[int]:
    """创建角色"""
    query = """
        INSERT INTO roles (name, code, description, status)
        VALUES (%s, %s, %s, %s)
    """
    params = (
        role_data.name,
        role_data.code,
        role_data.description,
        role_data.status
    )
    try:
        return _execute_insert(query, params)
    except Error as e:
        print(f"创建角色失败: {e}")
        return None


def get_role_by_id(role_id: int) -> Optional[Role]:
    """根据ID获取角色"""
    query = """
        SELECT id, name, code, description, status, created_at, updated_at
        FROM roles WHERE id = %s
    """
    result = _execute_query(query, (role_id,))
    if result and len(result) > 0:
        return Role(**result[0])
    return None


def get_all_roles() -> List[Role]:
    """获取所有角色"""
    query = """
        SELECT id, name, code, description, status, created_at, updated_at
        FROM roles ORDER BY created_at DESC
    """
    result = _execute_query(query)
    return [Role(**row) for row in result] if result else []


def update_role(role_id: int, role_data: RoleUpdate) -> bool:
    """更新角色"""
    update_fields = []
    params = []

    for field, value in role_data.dict(exclude_unset=True).items():
        if value is not None:
            update_fields.append(f"{field} = %s")
            params.append(value)

    if not update_fields:
        return False

    query = f"UPDATE roles SET {', '.join(update_fields)}, updated_at = NOW() WHERE id = %s"
    params.append(role_id)

    try:
        _execute_query(query, tuple(params), fetch=False)
        return True
    except Error as e:
        print(f"更新角色失败: {e}")
        return False


def delete_role(role_id: int) -> bool:
    """删除角色"""
    query = "DELETE FROM roles WHERE id = %s"
    try:
        _execute_query(query, (role_id,), fetch=False)
        return True
    except Error as e:
        print(f"删除角色失败: {e}")
        return False


def get_role_with_permissions(role_id: int) -> Optional[RoleWithPermissions]:
    """获取角色及其权限信息"""
    role = get_role_by_id(role_id)
    if not role:
        return None

    # 获取角色的权限
    query = """
        SELECT p.id, p.name, p.code, p.type, p.parent_id, p.path, p.method,
               p.description, p.status, p.created_at, p.updated_at
        FROM permissions p
        INNER JOIN role_permissions rp ON p.id = rp.permission_id
        WHERE rp.role_id = %s AND p.status = 1
    """
    permissions_result = _execute_query(query, (role_id,))
    permissions = [Permission(**row) for row in permissions_result] if permissions_result else []

    # 创建包含权限的角色对象
    role_dict = role.dict()
    role_dict['permissions'] = permissions
    return RoleWithPermissions(**role_dict)


# ==================== 权限服务 ====================

def create_permission(permission_data: PermissionCreate) -> Optional[int]:
    """创建权限"""
    query = """
        INSERT INTO permissions (name, code, type, parent_id, path, method, description, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        permission_data.name,
        permission_data.code,
        permission_data.type,
        permission_data.parent_id,
        permission_data.path,
        permission_data.method,
        permission_data.description,
        permission_data.status
    )
    try:
        return _execute_insert(query, params)
    except Error as e:
        print(f"创建权限失败: {e}")
        return None


def get_permission_by_id(permission_id: int) -> Optional[Permission]:
    """根据ID获取权限"""
    query = """
        SELECT id, name, code, type, parent_id, path, method, description, status, created_at, updated_at
        FROM permissions WHERE id = %s
    """
    result = _execute_query(query, (permission_id,))
    if result and len(result) > 0:
        return Permission(**result[0])
    return None


def get_all_permissions() -> List[Permission]:
    """获取所有权限"""
    query = """
        SELECT id, name, code, type, parent_id, path, method, description, status, created_at, updated_at
        FROM permissions ORDER BY created_at DESC
    """
    result = _execute_query(query)
    return [Permission(**row) for row in result] if result else []


def update_permission(permission_id: int, permission_data: PermissionUpdate) -> bool:
    """更新权限"""
    update_fields = []
    params = []

    for field, value in permission_data.dict(exclude_unset=True).items():
        if value is not None:
            update_fields.append(f"{field} = %s")
            params.append(value)

    if not update_fields:
        return False

    query = f"UPDATE permissions SET {', '.join(update_fields)}, updated_at = NOW() WHERE id = %s"
    params.append(permission_id)

    try:
        _execute_query(query, tuple(params), fetch=False)
        return True
    except Error as e:
        print(f"更新权限失败: {e}")
        return False


def delete_permission(permission_id: int) -> bool:
    """删除权限"""
    query = "DELETE FROM permissions WHERE id = %s"
    try:
        _execute_query(query, (permission_id,), fetch=False)
        return True
    except Error as e:
        print(f"删除权限失败: {e}")
        return False


# ==================== 用户角色关联服务 ====================

def assign_roles_to_user(user_id: int, role_ids: List[int]) -> bool:
    """为用户分配角色"""
    if not role_ids:
        return False

    # 先删除现有的角色分配
    query_delete = "DELETE FROM user_roles WHERE user_id = %s"
    try:
        _execute_query(query_delete, (user_id,), fetch=False)

        # 插入新的角色分配
        query_insert = "INSERT INTO user_roles (user_id, role_id) VALUES (%s, %s)"
        connection = _get_connection()
        cursor = connection.cursor()

        for role_id in role_ids:
            cursor.execute(query_insert, (user_id, role_id))

        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Error as e:
        print(f"为用户分配角色失败: {e}")
        return False


def get_user_roles(user_id: int) -> List[UserRole]:
    """获取用户的角色关联"""
    query = """
        SELECT id, user_id, role_id, created_at
        FROM user_roles WHERE user_id = %s
    """
    result = _execute_query(query, (user_id,))
    return [UserRole(**row) for row in result] if result else []


def remove_user_role(user_id: int, role_id: int) -> bool:
    """移除用户的角色"""
    query = "DELETE FROM user_roles WHERE user_id = %s AND role_id = %s"
    try:
        _execute_query(query, (user_id, role_id), fetch=False)
        return True
    except Error as e:
        print(f"移除用户角色失败: {e}")
        return False


# ==================== 角色权限关联服务 ====================

def assign_permissions_to_role(role_id: int, permission_ids: List[int]) -> bool:
    """为角色分配权限"""
    if not permission_ids:
        return False

    # 先删除现有的权限分配
    query_delete = "DELETE FROM role_permissions WHERE role_id = %s"
    try:
        _execute_query(query_delete, (role_id,), fetch=False)

        # 插入新的权限分配
        query_insert = "INSERT INTO role_permissions (role_id, permission_id) VALUES (%s, %s)"
        connection = _get_connection()
        cursor = connection.cursor()

        for permission_id in permission_ids:
            cursor.execute(query_insert, (role_id, permission_id))

        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Error as e:
        print(f"为角色分配权限失败: {e}")
        return False


def get_role_permissions(role_id: int) -> List[RolePermission]:
    """获取角色的权限关联"""
    query = """
        SELECT id, role_id, permission_id, created_at
        FROM role_permissions WHERE role_id = %s
    """
    result = _execute_query(query, (role_id,))
    return [RolePermission(**row) for row in result] if result else []


def remove_role_permission(role_id: int, permission_id: int) -> bool:
    """移除角色的权限"""
    query = "DELETE FROM role_permissions WHERE role_id = %s AND permission_id = %s"
    try:
        _execute_query(query, (role_id, permission_id), fetch=False)
        return True
    except Error as e:
        print(f"移除角色权限失败: {e}")
        return False


# ==================== 用户认证服务 ====================

def authenticate_user(username: str, password: str) -> Optional[User]:
    """用户认证"""
    query = """
        SELECT id, username, email, phone, nickname, real_name, gender, birthday,
               avatar, status, is_deleted, last_login_time, last_login_ip,
               created_at, updated_at
        FROM users
        WHERE username = %s AND password = %s AND is_deleted = 0 AND status = 1
    """
    result = _execute_query(query, (username, _hash_password(password)))
    if result and len(result) > 0:
        return User(**result[0])
    return None


def update_user_login_info(user_id: int, ip_address: str) -> bool:
    """更新用户登录信息"""
    query = """
        UPDATE users
        SET last_login_time = NOW(), last_login_ip = %s, updated_at = NOW()
        WHERE id = %s
    """
    try:
        _execute_query(query, (ip_address, user_id), fetch=False)
        return True
    except Error as e:
        print(f"更新用户登录信息失败: {e}")
        return False
