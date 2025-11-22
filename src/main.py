#!/usr/bin/env python3
"""
主入口文件 - MySQL 连接池测试和数据库初始化
"""

import mysql.connector
from mysql.connector import pooling, Error

# 动态导入配置
import sys
import os
sys.path.append(os.path.dirname(__file__))
from config import get_database_config

def create_connection_pool():
    """创建 MySQL 连接池"""
    try:
        db_config = get_database_config()

        # 提取连接池相关配置
        pool_config = db_config.copy()
        pool_name = pool_config.pop('pool_name')
        pool_size = pool_config.pop('pool_size')

        connection_pool = pooling.MySQLConnectionPool(
            pool_name=pool_name,
            pool_size=pool_size,
            **pool_config
        )

        print("✓ MySQL 连接池创建成功")
        return connection_pool
    except Error as e:
        print(f"✗ 创建连接池失败: {e}")
        raise

def mysql_connection_test(connection_pool):
    """测试连接"""
    try:
        connection = connection_pool.get_connection()
        if connection.is_connected():
            print("✓ 连接测试成功")
            # 获取服务器信息
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f" MySQL 版本: {version[0]}")
            cursor.close()
        connection.close()
        return True
    except Error as e:
        print(f"✗ 连接测试失败: {e}")
        return False

def create_schema(connection_pool):
    """创建 tools schema"""
    try:
        connection = connection_pool.get_connection()
        cursor = connection.cursor()

        # 检查 schema 是否已存在
        cursor.execute("SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = 'tools'")
        result = cursor.fetchone()

        if result:
            print("schema 'tools' 已存在，省略创建")
        else:
            cursor.execute("CREATE SCHEMA `tools`")
            print("✓ schema 'tools' 创建成功")

        cursor.close()
        connection.close()
    except Error as e:
        print(f"✗ 检查或创建 schema 失败: {e}")
        raise

def create_test_table(connection_pool):
    """创建测试表"""
    try:
        connection = connection_pool.get_connection()
        cursor = connection.cursor()

        cursor.execute("USE `tools`")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS `test_table` (
                `id` INT AUTO_INCREMENT PRIMARY KEY,
                `name` VARCHAR(100) NOT NULL,
                `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ 测试表 'test_table' 创建成功")

        cursor.close()
        connection.close()
    except Error as e:
        print(f"✗ 创建测试表失败: {e}")
        raise

def create_bpmn_tables(connection_pool):
    """创建 BPMN 配置相关表"""
    try:
        connection = connection_pool.get_connection()
        cursor = connection.cursor()

        # 读取 SQL 文件
        sql_file_path = os.path.join(os.path.dirname(__file__), '..', 'create_bpmn_tables.sql')
        if not os.path.exists(sql_file_path):
            print(f"✗ SQL 文件不存在: {sql_file_path}")
            return False

        print("正在创建 BPMN 配置表...")
        with open(sql_file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()

        # 分割 SQL 语句并执行
        sql_statements = []
        current_statement = []

        for line in sql_content.split('\n'):
            line = line.strip()
            if line and not line.startswith('--') and not line.startswith('/*') and not line.startswith('*/'):
                current_statement.append(line)
                if line.endswith(';'):
                    sql_statements.append(' '.join(current_statement))
                    current_statement = []

        # 执行每个 SQL 语句
        success_count = 0
        for statement in sql_statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                    success_count += 1
                except Error as e:
                    if "already exists" not in str(e).lower():
                        print(f"执行 SQL 失败: {e}")
                        print(f"SQL: {statement[:100]}...")
                        continue

        print(f"✓ BPMN 配置表创建完成，执行了 {success_count} 条 SQL 语句")
        cursor.close()
        connection.close()
        return True

    except Exception as e:
        print(f"✗ 创建 BPMN 配置表失败: {e}")
        return False

def main():
    """主函数 - MySQL 数据库初始化"""
    print("开始 MySQL 连接池测试和数据库初始化...")

    try:
        # 1. 创建连接池
        pool = create_connection_pool()

        # 2. 测试连接
        if not mysql_connection_test(pool):
            return

        # 3. 创建 schema
        create_schema(pool)

        # 4. 创建测试表
        create_test_table(pool)

        # 5. 创建 BPMN 表
        if not create_bpmn_tables(pool):
            print("⚠️  BPMN 表创建失败，请检查 SQL 文件")

        print("\n✅ 数据库初始化完成!")

    except Exception as e:
        print(f"\n❌ 执行失败: {e}")

def serve():
    """启动 API 服务"""
    try:
        from .api import start_server
        print("启动 API 服务...")
        start_server()
    except Exception as e:
        print(f"启动服务失败: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        serve()
    else:
        main()
