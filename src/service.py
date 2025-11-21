"""
数据库服务模块 - MySQL CRUD 操作
"""

from typing import List, Dict, Optional, Any
from mysql.connector import Error
# 动态导入配置
import sys
import os
sys.path.append(os.path.dirname(__file__))
from config import get_database_config

# 获取全局连接池
_connection_pool = None

def get_connection_pool():
    """获取连接池实例"""
    global _connection_pool
    if _connection_pool is None:
        from mysql.connector import pooling
        db_config = get_database_config()

        # 分离连接池配置
        pool_config = db_config.copy()
        pool_name = pool_config.pop('pool_name')
        pool_size = pool_config.pop('pool_size')

        _connection_pool = pooling.MySQLConnectionPool(
            pool_name=pool_name,
            pool_size=pool_size,
            **pool_config
        )
    return _connection_pool

# TestTable 相关 CRUD 操作

def create_test_record(name: str) -> Optional[int]:
    """创建测试记录

    Args:
        name: 记录名称

    Returns:
        创建的记录的 ID，如果失败返回 None
    """
    try:
        pool = get_connection_pool()
        conn = pool.get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO `test_table` (`name`) VALUES (%s)"
        cursor.execute(query, (name,))
        conn.commit()

        record_id = cursor.lastrowid

        cursor.close()
        conn.close()
        return record_id
    except Error as e:
        print(f"创建测试记录失败: {e}")
        return None

def get_test_record(record_id: int) -> Optional[Dict[str, Any]]:
    """获取单个测试记录

    Args:
        record_id: 记录ID

    Returns:
        记录字典或 None
    """
    try:
        pool = get_connection_pool()
        conn = pool.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM `test_table` WHERE `id` = %s"
        cursor.execute(query, (record_id,))
        result = cursor.fetchone()

        cursor.close()
        conn.close()

        # 转换 datetime 为字符串
        if result and 'created_at' in result:
            result['created_at'] = result['created_at'].isoformat() if result['created_at'] else None

        return result
    except Error as e:
        print(f"获取测试记录失败: {e}")
        return None

def get_all_test_records() -> List[Dict[str, Any]]:
    """获取所有测试记录

    Returns:
        记录字典列表
    """
    try:
        pool = get_connection_pool()
        conn = pool.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM `test_table` ORDER BY `created_at` DESC"
        cursor.execute(query)
        results = cursor.fetchall()

        cursor.close()
        conn.close()

        # 转换所有记录的 datetime 为字符串
        for result in results:
            if 'created_at' in result and result['created_at']:
                result['created_at'] = result['created_at'].isoformat()

        return results
    except Error as e:
        print(f"获取所有测试记录失败: {e}")
        return []

def update_test_record(record_id: int, name: str) -> bool:
    """更新测试记录

    Args:
        record_id: 记录ID
        name: 新名称

    Returns:
        是否更新成功
    """
    try:
        pool = get_connection_pool()
        conn = pool.get_connection()
        cursor = conn.cursor()

        query = "UPDATE `test_table` SET `name` = %s WHERE `id` = %s"
        cursor.execute(query, (name, record_id))
        conn.commit()

        success = cursor.rowcount > 0

        cursor.close()
        conn.close()
        return success
    except Error as e:
        print(f"更新测试记录失败: {e}")
        return False

def delete_test_record(record_id: int) -> bool:
    """删除测试记录

    Args:
        record_id: 记录ID

    Returns:
        是否删除成功
    """
    try:
        pool = get_connection_pool()
        conn = pool.get_connection()
        cursor = conn.cursor()

        query = "DELETE FROM `test_table` WHERE `id` = %s"
        cursor.execute(query, (record_id,))
        conn.commit()

        success = cursor.rowcount > 0

        cursor.close()
        conn.close()
        return success
    except Error as e:
        print(f"删除测试记录失败: {e}")
        return False

# 数据库健康检查

def check_database_connection() -> bool:
    """检查数据库连接是否正常"""
    try:
        pool = get_connection_pool()
        conn = pool.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1")
        cursor.fetchone()

        cursor.close()
        conn.close()
        return True
    except Error as e:
        print(f"数据库连接检查失败: {e}")
        return False
