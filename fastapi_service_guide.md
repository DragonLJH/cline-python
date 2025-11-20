# FastAPI MySQL CRUD 服务搭建指南

本文档详细记录了基于 FastAPI 和 MySQL 的 REST API 服务搭建过程，包括完整的 CRUD 操作接口实现。

## 🎯 项目概述

本项目构建了一个完整的 Web API 服务，提供对 MySQL `tools` 数据库中的 `test_table` 表的完整 CRUD 操作。

### 技术栈
- **Web 框架**: FastAPI 0.104.1
- **ASGI 服务器**: Uvicorn 0.24.0
- **数据库**: MySQL 8.0.27 (连接池)
- **配置管理**: YAML + PyYAML
- **数据验证**: Pydantic

## 📋 实现步骤

### 1. 添加项目依赖

在 `requirements.txt` 中添加以下依赖：

```
mysql-connector-python==8.0.33
pyyaml==6.0
fastapi==0.104.1
uvicorn[standard]==0.24.0
```

安装依赖：
```bash
pip3 install -r requirements.txt
```

### 2. 扩展服务配置

在 `config.yml` 中添加服务配置：

```yaml
database:
  host: localhost
  port: 3307
  user: root
  password: ""
  unix_socket: "/Users/longjinhuang/mysql_3307_data/mysql.sock"
  database: tools
  pool_name: mypool
  pool_size: 5

service:
  host: "0.0.0.0"
  port: 8000
  debug: false
```

### 3. 创建数据库服务模块 (`src/service.py`)

数据库服务模块负责所有 MySQL 操作：

```python
from typing import List, Dict, Optional, Any
from mysql.connector import Error
import sys
import os
sys.path.append(os.path.dirname(__file__))
from config import get_database_config

# 全局连接池
_connection_pool = None

def get_connection_pool():
    global _connection_pool
    if _connection_pool is None:
        from mysql.connector import pooling
        db_config = get_database_config()

        pool_config = db_config.copy()
        pool_name = pool_config.pop('pool_name')
        pool_size = pool_config.pop('pool_size')

        _connection_pool = pooling.MySQLConnectionPool(
            pool_name=pool_name,
            pool_size=pool_size,
            **pool_config
        )
    return _connection_pool
```

#### CRUD 操作实现

- **Create**: `create_test_record(name: str) -> Optional[int]`
- **Read**: `get_test_record(record_id: int) -> Optional[Dict]`
- **Read All**: `get_all_test_records() -> List[Dict]`
- **Update**: `update_test_record(record_id: int, name: str) -> bool`
- **Delete**: `delete_test_record(record_id: int) -> bool`

### 4. 创建 API 接口 (`src/api.py`)

使用 FastAPI 定义 REST API 端点：

```python
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List
import uvicorn
import sys
import os
sys.path.append(os.path.dirname(__file__))
from config import get_service_config
from service import *  # 导入数据库操作函数

app = FastAPI(
    title="MySQL Tools API",
    description="提供 MySQL tools schema 的 test_table CRUD 操作接口",
    version="1.0.0"
)

# Pydantic 数据模型
class TestRecord(BaseModel):
    id: int
    name: str
    created_at: str

class TestRecordCreate(BaseModel):
    name: str

class TestRecordUpdate(BaseModel):
    name: str

# API 端点定义
@app.post("/api/tools", summary="创建测试记录")
async def create_record(record: TestRecordCreate):
    record_id = create_test_record(record.name)
    if record_id is None:
        raise HTTPException(status_code=500, detail="创建记录失败")
    return {"id": record_id, "message": "创建成功"}
```

### 5. 更新服务配置管理 (`src/config.py`)

```python
def get_service_config():
    """获取服务配置"""
    config = load_config()
    return config.get('service', {})
```

### 6. 主程序扩展 (`src/main.py`)

```python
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
```

## 🔗 API 接口说明

### 健康检查
```http
GET /health
```
响应: `{"status": "healthy", "database": "connected"}`

### 创建记录
```http
POST /api/tools
Content-Type: application/json

{
  "name": "测试记录"
}
```

### 获取所有记录
```http
GET /api/tools
```
响应: 记录数组，按创建时间倒序排列

### 获取单个记录
```http
GET /api/tools/{record_id}
```

### 更新记录
```http
PUT /api/tools/{record_id}
Content-Type: application/json

{
  "name": "新的记录名称"
}
```

### 删除记录
```http
DELETE /api/tools/{record_id}
```

## 🚀 运行服务

### 方法一：使用主程序
```bash
python3 src/main.py serve
```

### 方法二：直接使用 Uvicorn
```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

服务信息：
- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health
- ReDoc 文档: http://localhost:8000/redoc

## 🧪 接口测试

### 1. 健康检查
```bash
curl -X GET http://localhost:8000/health
# {"status":"healthy","database":"connected"}
```

### 2. 创建记录
```bash
curl -X POST http://localhost:8000/api/tools \
     -H "Content-Type: application/json" \
     -d '{"name": "测试记录1"}'
# {"id":1,"message":"创建成功"}
```

### 3. 获取所有记录
```bash
curl -X GET http://localhost:8000/api/tools
# [{"id":1,"name":"测试记录1","created_at":"2025-11-21T00:47:10"}]
```

### 4. 获取单个记录
```bash
curl -X GET http://localhost:8000/api/tools/1
# {"id":1,"name":"测试记录1","created_at":"2025-11-21T00:47:10"}
```

### 5. 更新记录
```bash
curl -X PUT http://localhost:8000/api/tools/1 \
     -H "Content-Type: application/json" \
     -d '{"name": "更新后的记录"}'
# {"message":"更新成功"}
```

### 6. 删除记录
```bash
curl -X DELETE http://localhost:8000/api/tools/1
# {"message":"删除成功"}
```

## 📊 API 接口信息

```http
GET /api/info
```

响应：
```json
{
  "version": "1.0.0",
  "database_schema": "tools",
  "table": "test_table",
  "endpoints": [
    "GET /health - 健康检查",
    "GET /api/tools - 获取所有记录",
    "GET /api/tools/{id} - 获取单个记录",
    "POST /api/tools - 创建记录",
    "PUT /api/tools/{id} - 更新记录",
    "DELETE /api/tools/{id} - 删除记录"
  ]
}
```

## 🔧 技术特性

- ✅ MySQL 连接池管理
- ✅ 异步 Web API 支持
- ✅ 自动 API 文档生成
- ✅ 请求/响应数据验证
- ✅ 错误处理和状态码
- ✅ Datetime 字段序列化处理
- ✅ RESTful API 设计规范

## 🐛 故障排除

### 常见问题

1. **导入错误**: 确保所有相对导入都正确处理
2. **端口占用**: 检查端口 8000 是否被其他服务占用
3. **数据库连接**: 确认 MySQL 服务正在运行且配置正确
4. **编码问题**: FastAPI 默认使用 UTF-8 编码，确保请求数据正确

### 调试模式

开启调试模式：
```yaml
# config.yml
service:
  debug: true
```

然后重启服务以查看详细错误信息。

---

本指南包含了完整的 FastAPI REST API 搭建流程，从依赖安装到接口测试，确保开发者可以快速搭建和部署基于 MySQL 的 Web 服务。
