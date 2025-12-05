#!/usr/bin/env python3
"""
MyApp 主入口文件

用户权限管理系统的主入口，负责数据库初始化和API服务启动
"""

import mysql.connector
from mysql.connector import pooling, Error
import sys
import os

# 动态导入配置和模块
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from config import get_myapp_database_config
from myapp_sql_main.service import get_connection_pool, check_database_connection


def create_myapp_connection_pool():
    """创建MyApp数据库连接池"""
    try:
        db_config = get_myapp_database_config()
        pool_config = db_config.copy()
        pool_name = pool_config.pop('pool_name')
        pool_size = pool_config.pop('pool_size')

        connection_pool = pooling.MySQLConnectionPool(
            pool_name=pool_name,
            pool_size=pool_size,
            **pool_config
        )

        print("✓ MyApp 数据库连接池创建成功")
        return connection_pool
    except Error as e:
        print(f"✗ 创建 MyApp 连接池失败: {e}")
        raise


def myapp_connection_test(connection_pool):
    """测试MyApp数据库连接"""
    try:
        connection = connection_pool.get_connection()
        if connection.is_connected():
            print("✓ MyApp 连接测试成功")
            # 获取服务器信息
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f" MySQL 版本: {version[0]}")
            cursor.close()
        connection.close()
        return True
    except Error as e:
        print(f"✗ MyApp 连接测试失败: {e}")
        return False


def create_myapp_schema(connection_pool):
    """创建myapp数据库（如果不存在）"""
    try:
        connection = connection_pool.get_connection()
        cursor = connection.cursor()

        # 检查数据库是否存在
        cursor.execute("SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = 'myapp'")
        result = cursor.fetchone()

        if result:
            print("数据库 'myapp' 已存在，跳过创建")
        else:
            cursor.execute("CREATE DATABASE myapp DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print("✓ 数据库 'myapp' 创建成功")

        cursor.close()
        connection.close()
    except Error as e:
        print(f"✗ 检查或创建数据库失败: {e}")
        raise


def execute_sql_file(connection_pool, sql_file_path: str, description: str = "SQL文件"):
    """执行SQL文件"""
    try:
        if not os.path.exists(sql_file_path):
            print(f"✗ SQL文件不存在: {sql_file_path}")
            return False

        print(f"正在执行 {description}...")

        # 读取并执行SQL文件
        with open(sql_file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()

        # 分割SQL语句并执行
        sql_statements = []
        current_statement = []

        for line in sql_content.split('\n'):
            line = line.strip()
            if line and not line.startswith('--') and not line.startswith('/*') and not line.startswith('*/'):
                current_statement.append(line)
                if line.endswith(';'):
                    sql_statements.append(' '.join(current_statement))
                    current_statement = []

        # 执行每个SQL语句
        connection = connection_pool.get_connection()
        cursor = connection.cursor()

        success_count = 0
        for statement in sql_statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                    success_count += 1
                except Error as e:
                    if "already exists" not in str(e).lower() and "duplicate" not in str(e).lower():
                        print(f"执行SQL失败: {e}")
                        print(f"SQL: {statement[:100]}...")
                        continue

        connection.commit()
        cursor.close()
        connection.close()

        print(f"✓ {description} 执行完成，成功执行 {success_count} 条SQL语句")
        return True

    except Exception as e:
        print(f"✗ 执行 {description} 失败: {e}")
        return False


def init_myapp_database():
    """初始化MyApp数据库"""
    print("开始 MyApp 数据库初始化...")

    try:
        # 1. 创建连接池（连接到默认数据库）
        pool = create_myapp_connection_pool()

        # 2. 测试连接
        if not myapp_connection_test(pool):
            return False

        # 3. 创建myapp数据库
        create_myapp_schema(pool)

        # 4. 执行myapp初始化SQL
        sql_file_path = os.path.join(os.path.dirname(__file__), '..', '..', 'sql', 'myapp_init.sql')
        if not execute_sql_file(pool, sql_file_path, "MyApp数据库初始化"):
            print("⚠️ MyApp数据库初始化失败，请检查SQL文件")
            return False

        print("\n✅ MyApp数据库初始化完成!")
        return True

    except Exception as e:
        print(f"\n❌ MyApp数据库初始化失败: {e}")
        return False


def start_myapp_server():
    """启动MyApp API服务"""
    try:
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
        import uvicorn

        # 创建独立的MyApp应用
        app = FastAPI(
            title="MyApp 用户权限管理系统",
            description="基于FastAPI的完整用户权限管理API",
            version="1.0.0",
            docs_url="/docs",
            openapi_url="/openapi.json"
        )

        # 配置CORS跨域
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # 生产环境中应该设置具体的域名
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # 导入MyApp路由
        try:
            from .api import router as myapp_router
            app.include_router(myapp_router)
        except ImportError:
            from myapp_sql_main.api import router as myapp_router
            app.include_router(myapp_router)

        # 使用默认配置
        host = "0.0.0.0"
        port = 8000

        print(f"🚀 启动 MyApp API 服务于 http://{host}:{port}")
        print("📚 MyApp API文档: http://localhost:8000/docs")
        print("🔍 MyApp健康检查: http://localhost:8000/api/myapp/health")
        print("🌐 CORS跨域支持已启用")

        uvicorn.run(
            app,  # 直接运行MyApp应用
            host=host,
            port=port,
            reload=False
        )

    except Exception as e:
        print(f"启动MyApp服务失败: {e}")
        import traceback
        traceback.print_exc()


def main():
    """MyApp主函数"""
    print("MyApp 用户权限管理系统")
    print("=" * 40)

    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        # 启动服务
        start_myapp_server()
    else:
        # 初始化数据库
        init_myapp_database()


if __name__ == "__main__":
    main()
