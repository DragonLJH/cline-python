# MySQL 连接池设置与数据库初始化指南

本文档记录了基于本地 MySQL 8.0.27 安装，使用 Python 创建连接池、测试连接、创建 schema 和测试表的详细步骤。

## 环境要求

- macOS Ventura
- MySQL 8.0.27 (已预先安装)
- Python 3.x

## 依赖安装

在使用 Python 运行脚本前，需要安装必要的依赖。

### 使用 pip3 安装依赖

```bash
pip3 install -r requirements.txt
```

requirements.txt 内容：
```
mysql-connector-python==8.0.33
pyyaml==6.0
```

## MySQL 配置

### 1. 创建自定义配置文件

在项目目录创建 `my-2.cnf` (或指定路径)：

```
[mysqld]
port=3307
datadir=/Users/longjinhuang/mysql_3307_data
socket=/Users/longjinhuang/mysql_3307_data/mysql.sock
pid-file=/Users/longjinhuang/mysql_3307_data/mysql.pid
log-error=/Users/longjinhuang/mysql_3307_data/mysql.log
user=longjinhuang

# 基本配置，可根据需要扩展
innodb_data_home_dir=/Users/longjinhuang/mysql_3307_data
innodb_log_group_home_dir=/Users/longjinhuang/mysql_3307_data
innodb_flush_log_at_trx_commit=1
innodb_log_file_size=48M
innodb_buffer_pool_size=128M

[mysql]
user=root
password=

[client]
port=3307
socket=/Users/longjinhuang/mysql_3307_data/mysql.sock
```

### 2. 初始化数据目录

```bash
mkdir ~/mysql_3307_data
/usr/local/mysql/bin/mysqld --defaults-file=./my-2.cnf --initialize-insecure --user=longjinhuang
```

### 3. 启动 MySQL 服务

```bash
/usr/local/mysql/bin/mysqld --defaults-file=./my-2.cnf --user=longjinhuang &
```

### 4. 停止 MySQL 服务

```bash
/usr/local/mysql/bin/mysqladmin -u root -S ~/mysql_3307_data/mysql.sock shutdown
```

### 5. 连接 MySQL 数据库

通过 socket 连接：
```bash
/usr/local/mysql/bin/mysql -u root -S ~/mysql_3307_data/mysql.sock
```

通过端口连接：
```bash
/usr/local/mysql/bin/mysql -u root -P 3307
```

## Python 配置管理

### 应用程序配置

项目使用 `config.yml` 文件管理数据库配置：

```yaml
database:
  host: localhost
  port: 3307
  user: root
  password: ""
  unix_socket: "/Users/longjinhuang/mysql_3307_data/mysql.sock"
  database: information_schema
  pool_name: mypool
  pool_size: 5
```

### 配置类实现

`src/config.py` 提供配置加载功能：

```python
import yaml
import os

def load_config(config_path=None):
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yml')

    if not os.path.isfile(config_path):
        # 返回默认配置
        return {
            'database': {
                'host': 'localhost',
                'port': 3307,
                'user': 'root',
                'password': '',
                'unix_socket': '/Users/longjinhuang/mysql_3307_data/mysql.sock',
                'database': 'information_schema',
                'pool_name': 'mypool',
                'pool_size': 5
            }
        }

    with open(config_path, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)

def get_database_config():
    """获取数据库配置"""
    config = load_config()
    return config['database']
```

## Python 代码实现

### 1. 连接池创建

```python
import mysql.connector
from mysql.connector import pooling, Error

def create_connection_pool():
    config = {
        'host': 'localhost',
        'port': 3307,
        'user': 'root',
        'password': '',
        'unix_socket': '/Users/longjinhuang/mysql_3307_data/mysql.sock',
        'database': 'information_schema'
    }

    connection_pool = pooling.MySQLConnectionPool(
        pool_name="mypool",
        pool_size=5,
        **config
    )

    return connection_pool
```

### 2. 连接测试

```python
def test_connection(connection_pool):
    connection = connection_pool.get_connection()
    if connection.is_connected():
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"MySQL 版本: {version[0]}")
        cursor.close()
    connection.close()
    return True
```

### 3. 创建 schema 和表

```python
def create_schema(connection_pool):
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

def create_test_table(connection_pool):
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
```

## 运行脚本

执行完整的初始化脚本：

```bash
python3 src/main.py
```

期望输出：
```
开始 MySQL 连接池测试和数据库初始化...
✓ MySQL 连接池创建成功
✓ 连接测试成功
 MySQL 版本: 8.0.27
schema 'tools' 已存在，省略创建
✓ 测试表 'test_table' 创建成功

✅ 所有步骤完成成功!
```

## 验证结果

可以手动验证创建的数据库和表：

```sql
-- 查看 schema
SHOW SCHEMAS;

-- 使用 tools 数据库
USE tools;

-- 查看表
SHOW TABLES;

-- 查看表结构
DESCRIBE test_table;
```

## 注意事项

1. 确保 MySQL 服务正在运行
2. 配置文件路径需要根据实际情况调整
3. 首次运行后应为 root 用户设置密码
4. 这个实例完全独立于默认 MySQL 安装
5. 数据目录位于 `/Users/longjinhuang/mysql_3307_data`

## 故障排除

- 如果连接失败，检查 MySQL 服务是否启动
- 确认端口 3307 未被占用
- 检查 socket 文件权限
- 查看 MySQL 日志：`~/mysql_3307_data/mysql.log`
