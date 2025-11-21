"""
FastAPI 服务接口 - 提供 test_table 的 CRUD API
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os
# 动态导入配置
import sys
import os
sys.path.append(os.path.dirname(__file__))
from config import get_service_config
from service import (
    create_test_record,
    get_test_record,
    get_all_test_records,
    update_test_record,
    delete_test_record,
    check_database_connection
)

app = FastAPI(
    title="MySQL Tools API",
    description="提供 MySQL tools schema 的 test_table CRUD 操作接口",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# Pydantic 模型定义
from datetime import datetime

class TestRecord(BaseModel):
    id: int
    name: str
    created_at: str  # 使用字符串来避免 datetime 序列化问题

class TestRecordCreate(BaseModel):
    name: str

class TestRecordUpdate(BaseModel):
    name: str

# 健康检查接口
@app.get("/health", summary="服务健康检查")
async def health_check():
    """检查服务和数据库连接状态"""
    db_status = check_database_connection()
    return {
        "status": "healthy" if db_status else "unhealthy",
        "database": "connected" if db_status else "disconnected"
    }

# CRUD 接口
@app.post("/api/tools", response_model=dict, summary="创建测试记录")
async def create_record(record: TestRecordCreate):
    """创建新的测试记录

    - **name**: 记录名称
    """
    record_id = create_test_record(record.name)
    if record_id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建记录失败"
        )

    return {"id": record_id, "message": "创建成功"}

@app.get("/api/tools", response_model=List[TestRecord], summary="获取所有测试记录")
async def get_all_records():
    """获取所有测试记录，按创建时间倒序排列"""
    records = get_all_test_records()
    return records

@app.get("/api/tools/{record_id}", response_model=TestRecord, summary="获取单个测试记录")
async def get_record(record_id: int):
    """获取指定ID的测试记录

    - **record_id**: 记录的唯一标识ID
    """
    record = get_test_record(record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"找不到ID为 {record_id} 的记录"
        )
    return record

@app.put("/api/tools/{record_id}", response_model=dict, summary="更新测试记录")
async def update_record(record_id: int, record: TestRecordUpdate):
    """更新指定的测试记录

    - **record_id**: 要更新的记录ID
    - **name**: 新的记录名称
    """
    success = update_test_record(record_id, record.name)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"无法找到或更新ID为 {record_id} 的记录"
        )
    return {"message": "更新成功"}

@app.delete("/api/tools/{record_id}", response_model=dict, summary="删除测试记录")
async def delete_record(record_id: int):
    """删除指定的测试记录

    - **record_id**: 要删除的记录ID
    """
    success = delete_test_record(record_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"无法找到ID为 {record_id} 的记录"
        )
    return {"message": "删除成功"}

# API 信息端点
@app.get("/api/info", summary="API信息")
async def api_info():
    """获取API基本信息"""
    return {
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

def start_server():
    """启动服务"""
    service_config = get_service_config()
    host = service_config.get('host', '0.0.0.0')
    port = service_config.get('port', 8000)

    print(f"🚀 启动 FastAPI 服务于 http://{host}:{port}")
    print("📚 API文档: http://localhost:8000/docs")
    print("📋 健康检查: http://localhost:8000/health")

    uvicorn.run(
        "src.api:app",
        host=host,
        port=port,
        reload=False
    )

if __name__ == "__main__":
    start_server()
