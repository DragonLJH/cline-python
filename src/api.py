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

# BPMN 配置服务导入
from bpmn_crud import (
    bpmn_crud_create, bpmn_crud_get_all, bpmn_crud_get_by_id,
    bpmn_crud_update, bpmn_crud_delete, get_bpmn_config_from_db
)
from mysql.connector import pooling, Error
from config import get_database_config

# Pydantic 模型定义
from pydantic import BaseModel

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

# BPMN 配置相关接口
@app.get("/api/bpmn/config", summary="获取BPMN配置")
async def get_bpmn_config(config_id: Optional[int] = None):
    """获取BPMN配置信息，重组为JSON格式

    - **config_id**: 可选的配置ID，如果不提供则返回最新的配置
    """
    config_data = get_bpmn_config_from_db(config_id)
    if "error" in config_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if "未找到" in config_data["error"] else status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=config_data["error"]
        )
    return config_data

@app.get("/api/bpmn/configs", summary="获取所有BPMN配置版本")
async def get_bpmn_configs():
    """获取所有可用的BPMN配置版本信息"""
    try:
        db_config = get_database_config()
        pool_config = db_config.copy()
        pool_name = pool_config.pop('pool_name')
        pool_size = pool_config.pop('pool_size')

        connection_pool = pooling.MySQLConnectionPool(
            pool_name=pool_name,
            pool_size=pool_size,
            **pool_config
        )
        connection = connection_pool.get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT id, version, description, created_at, updated_at FROM bpmn_configs ORDER BY created_at DESC")

        configs = cursor.fetchall()
        cursor.close()
        connection.close()

        return configs

    except Error as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取配置列表失败: {str(e)}"
        )

# ===================== BPMN 表 CRUD 接口 =====================

# 1. bpmn_configs - 主配置表
@app.post("/api/bpmn/configs", summary="创建BPMN配置")
async def create_bpmn_config(version: str, description: str = ""):
    """创建新的BPMN配置"""
    data = {"version": version, "description": description}
    return bpmn_crud_create("bpmn_configs", data)

@app.get("/api/bpmn/configs/list", summary="获取所有BPMN配置")
async def get_all_bpmn_configs():
    """获取所有BPMN配置记录"""
    return bpmn_crud_get_all("bpmn_configs")

@app.get("/api/bpmn/configs/{config_id}", summary="获取BPMN配置详情")
async def get_bpmn_config_by_id(config_id: int):
    """获取指定的BPMN配置"""
    return bpmn_crud_get_by_id("bpmn_configs", config_id)

@app.put("/api/bpmn/configs/{config_id}", summary="更新BPMN配置")
async def update_bpmn_config(config_id: int, version: Optional[str] = None, description: Optional[str] = None):
    """更新BPMN配置"""
    data = {}
    if version is not None:
        data["version"] = version
    if description is not None:
        data["description"] = description
    if not data:
        raise HTTPException(status_code=400, detail="没有提供要更新的字段")
    return bpmn_crud_update("bpmn_configs", config_id, data)

@app.delete("/api/bpmn/configs/{config_id}", summary="删除BPMN配置")
async def delete_bpmn_config(config_id: int):
    """删除BPMN配置（级联删除关联数据）"""
    return bpmn_crud_delete("bpmn_configs", config_id)

# 2. bpmn_themes - 主题配置表
@app.post("/api/bpmn/themes", summary="创建主题配置")
async def create_bpmn_theme(config_id: int, property_panel_class: str = "bpmn-properties-panel",
                          id_field_label: str = "ID", id_field_readonly: bool = True,
                          name_field_label: str = "名称", name_field_readonly: bool = False,
                          attribute_field_readonly: bool = False, save_button_text: str = "保存",
                          save_button_enabled: bool = True):
    """创建BPMN主题配置"""
    data = {
        "config_id": config_id,
        "property_panel_class": property_panel_class,
        "id_field_label": id_field_label,
        "id_field_readonly": id_field_readonly,
        "name_field_label": name_field_label,
        "name_field_readonly": name_field_readonly,
        "attribute_field_readonly": attribute_field_readonly,
        "save_button_text": save_button_text,
        "save_button_enabled": save_button_enabled
    }
    return bpmn_crud_create("bpmn_themes", data)

@app.get("/api/bpmn/themes", summary="获取所有主题配置")
async def get_all_bpmn_themes(config_id: Optional[int] = None):
    """获取BPMN主题配置记录"""
    where_clause = f"config_id = {config_id}" if config_id else ""
    return bpmn_crud_get_all("bpmn_themes", where_clause)

@app.get("/api/bpmn/themes/{theme_id}", summary="获取主题配置详情")
async def get_bpmn_theme_by_id(theme_id: int):
    """获取指定的主题配置"""
    return bpmn_crud_get_by_id("bpmn_themes", theme_id)

@app.put("/api/bpmn/themes/{theme_id}", summary="更新主题配置")
async def update_bpmn_theme(theme_id: int, **data):
    """更新主题配置"""
    allowed_fields = ["property_panel_class", "id_field_label", "id_field_readonly",
                     "name_field_label", "name_field_readonly", "attribute_field_readonly",
                     "save_button_text", "save_button_enabled"]
    update_data = {k: v for k, v in data.items() if k in allowed_fields}
    if not update_data:
        raise HTTPException(status_code=400, detail="没有有效的更新字段")
    return bpmn_crud_update("bpmn_themes", theme_id, update_data)

@app.delete("/api/bpmn/themes/{theme_id}", summary="删除主题配置")
async def delete_bpmn_theme(theme_id: int):
    """删除主题配置"""
    return bpmn_crud_delete("bpmn_themes", theme_id)

# 3. bpmn_fields - 字段定义表
@app.post("/api/bpmn/fields", summary="创建字段定义")
async def create_bpmn_field(config_id: int, field_key: str, enabled: bool = True,
                          label: str = "", field_type: str = "text", read_only: bool = False,
                          placeholder: str = ""):
    """创建BPMN字段定义"""
    data = {
        "config_id": config_id,
        "field_key": field_key,
        "enabled": enabled,
        "label": label,
        "type": field_type,
        "read_only": read_only,
        "placeholder": placeholder
    }
    return bpmn_crud_create("bpmn_fields", data)

@app.get("/api/bpmn/fields", summary="获取所有字段定义")
async def get_all_bpmn_fields(config_id: Optional[int] = None, field_key: Optional[str] = None):
    """获取BPMN字段定义记录"""
    where_parts = []
    params = []
    if config_id:
        where_parts.append("config_id = %s")
        params.append(config_id)
    if field_key:
        where_parts.append("field_key = %s")
        params.append(field_key)
    where_clause = " AND ".join(where_parts)
    return bpmn_crud_get_all("bpmn_fields", where_clause, tuple(params))

@app.get("/api/bpmn/fields/{field_id}", summary="获取字段定义详情")
async def get_bpmn_field_by_id(field_id: int):
    """获取指定的字段定义"""
    return bpmn_crud_get_by_id("bpmn_fields", field_id)

# 4. bpmn_properties - 属性配置表
@app.post("/api/bpmn/properties", summary="创建属性配置")
async def create_bpmn_property(config_id: int, property_key: str, field_key: str = "attrs",
                             prop_type: str = "text", label: str = "",
                             placeholder: str = "", default_value: str = "",
                             textarea_rows: Optional[int] = None):
    """创建BPMN属性配置"""
    data = {
        "config_id": config_id,
        "property_key": property_key,
        "field_key": field_key,
        "type": prop_type,
        "label": label,
        "placeholder": placeholder,
        "default_value": default_value
    }
    if textarea_rows is not None:
        data["textarea_rows"] = textarea_rows
    return bpmn_crud_create("bpmn_properties", data)

@app.get("/api/bpmn/properties", summary="获取所有属性配置")
async def get_all_bpmn_properties(config_id: Optional[int] = None):
    """获取BPMN属性配置记录"""
    where_clause = f"config_id = {config_id}" if config_id else ""
    return bpmn_crud_get_all("bpmn_properties", where_clause)

# 5. bpmn_options - 选择项表
@app.post("/api/bpmn/options", summary="创建选择项")
async def create_bpmn_option(property_id: int, value: str, label: str, sort_order: int = 0):
    """创建BPMN选择项"""
    data = {
        "property_id": property_id,
        "value": value,
        "label": label,
        "sort_order": sort_order
    }
    return bpmn_crud_create("bpmn_options", data)

@app.get("/api/bpmn/options", summary="获取所有选择项")
async def get_all_bpmn_options(property_id: Optional[int] = None):
    """获取BPMN选择项记录"""
    where_clause = f"property_id = {property_id}" if property_id else ""
    return bpmn_crud_get_all("bpmn_options", where_clause)

# 6. bpmn_behaviors - 行为配置表
@app.post("/api/bpmn/behaviors", summary="创建行为配置")
async def create_bpmn_behavior(config_id: int, behavior_key: str, enabled: bool = True,
                             delay: Optional[int] = None, title: str = "",
                             message: str = "", confirm_text: str = "", cancel_text: str = ""):
    """创建BPMN行为配置"""
    data = {
        "config_id": config_id,
        "behavior_key": behavior_key,
        "enabled": enabled,
        "title": title,
        "message": message,
        "confirm_text": confirm_text,
        "cancel_text": cancel_text
    }
    if delay is not None:
        data["delay"] = delay
    return bpmn_crud_create("bpmn_behaviors", data)

# 7. bpmn_element_types - 元素类型表
@app.post("/api/bpmn/element-types", summary="创建元素类型")
async def create_bpmn_element_type(config_id: int, element_key: str, enabled: bool = True):
    """创建BPMN元素类型"""
    data = {
        "config_id": config_id,
        "element_key": element_key,
        "enabled": enabled
    }
    return bpmn_crud_create("bpmn_element_types", data)

@app.get("/api/bpmn/element-types", summary="获取所有元素类型")
async def get_all_bpmn_element_types(config_id: Optional[int] = None):
    """获取BPMN元素类型记录"""
    where_clause = f"config_id = {config_id}" if config_id else ""
    return bpmn_crud_get_all("bpmn_element_types", where_clause)

# 8. bpmn_element_fields - 元素字段关联表
@app.post("/api/bpmn/element-fields", summary="创建元素字段关联")
async def create_bpmn_element_field(element_type_id: int, field_key: str, sort_order: int = 0):
    """创建元素字段关联"""
    data = {
        "element_type_id": element_type_id,
        "field_key": field_key,
        "sort_order": sort_order
    }
    return bpmn_crud_create("bpmn_element_fields", data)

# 9. bpmn_element_attr_order - 元素属性顺序表
@app.post("/api/bpmn/element-attr-order", summary="创建元素属性顺序")
async def create_bpmn_element_attr_order(element_type_id: int, property_key: str, sort_order: int = 0):
    """创建元素属性顺序记录"""
    data = {
        "element_type_id": element_type_id,
        "property_key": property_key,
        "sort_order": sort_order
    }
    return bpmn_crud_create("bpmn_element_attr_order", data)

# 10. bpmn_i18n - 国际化配置表
@app.post("/api/bpmn/i18n", summary="创建国际化配置")
async def create_bpmn_i18n(config_id: int, enabled: bool = True, locale: str = "zh-CN"):
    """创建BPMN国际化配置"""
    data = {
        "config_id": config_id,
        "enabled": enabled,
        "locale": locale
    }
    return bpmn_crud_create("bpmn_i18n", data)

# 11. bpmn_i18n_messages - 国际化消息表
@app.post("/api/bpmn/i18n-messages", summary="创建国际化消息")
async def create_bpmn_i18n_message(i18n_id: int, message_key: str, message_value: str):
    """创建国际化消息"""
    data = {
        "i18n_id": i18n_id,
        "message_key": message_key,
        "message_value": message_value
    }
    return bpmn_crud_create("bpmn_i18n_messages", data)

# 12. bpmn_debug - 调试配置表
@app.post("/api/bpmn/debug", summary="创建调试配置")
async def create_bpmn_debug(config_id: int, enabled: bool = False):
    """创建BPMN调试配置"""
    data = {
        "config_id": config_id,
        "enabled": enabled
    }
    return bpmn_crud_create("bpmn_debug", data)

# 通用CRUD操作（用于其他表）
@app.get("/api/bpmn/{table_name}", summary="获取表的所有记录")
async def get_all_from_table(table_name: str, config_id: Optional[int] = None):
    """通用获取表所有记录接口"""
    allowed_tables = ["fields", "properties", "options", "behaviors",
                     "i18n", "i18n_messages", "debug"]
    if table_name not in allowed_tables:
        raise HTTPException(status_code=400, detail=f"不支持的表: {table_name}")

    db_table = f"bpmn_{table_name}"
    where_clause = f"config_id = {config_id}" if config_id and table_name not in ["options", "i18n_messages"] else ""
    return bpmn_crud_get_all(db_table, where_clause)

@app.get("/api/bpmn/{table_name}/{record_id}", summary="获取表记录详情")
async def get_record_from_table(table_name: str, record_id: int):
    """通用获取表记录详情接口"""
    allowed_tables = ["fields", "properties", "options", "behaviors",
                     "element_types", "element_fields", "element_attr_order",
                     "i18n", "i18n_messages", "debug"]
    if table_name not in allowed_tables:
        raise HTTPException(status_code=400, detail=f"不支持的表: {table_name}")

    db_table = f"bpmn_{table_name}"
    return bpmn_crud_get_by_id(db_table, record_id)

@app.put("/api/bpmn/{table_name}/{record_id}", summary="更新表记录")
async def update_record_in_table(table_name: str, record_id: int, **data):
    """通用更新表记录接口"""
    allowed_tables = ["fields", "properties", "options", "behaviors",
                     "element_types", "element_fields", "element_attr_order",
                     "i18n", "i18n_messages", "debug"]
    if table_name not in allowed_tables:
        raise HTTPException(status_code=400, detail=f"不支持的表: {table_name}")

    if not data:
        raise HTTPException(status_code=400, detail="没有提供要更新的字段")

    db_table = f"bpmn_{table_name}"
    return bpmn_crud_update(db_table, record_id, data)

@app.delete("/api/bpmn/{table_name}/{record_id}", summary="删除表记录")
async def delete_record_from_table(table_name: str, record_id: int):
    """通用删除表记录接口"""
    allowed_tables = ["fields", "properties", "options", "behaviors",
                     "element_types", "element_fields", "element_attr_order",
                     "i18n", "i18n_messages", "debug", "themes"]
    if table_name not in allowed_tables:
        raise HTTPException(status_code=400, detail=f"不支持的表: {table_name}")

    db_table = f"bpmn_{table_name}"
    return bpmn_crud_delete(db_table, record_id)

# API 信息端点
@app.get("/api/info", summary="API信息")
async def api_info():
    """获取API基本信息"""
    return {
        "version": "1.0.0",
        "database_schema": "tools",
        "tables": ["test_table", "bpmn_*(12个表)"],
        "endpoints": [
            "GET /health - 健康检查",
            "GET /api/tools - 获取所有测试记录",
            "GET /api/tools/{id} - 获取单个测试记录",
            "POST /api/tools - 创建测试记录",
            "PUT /api/tools/{id} - 更新测试记录",
            "DELETE /api/tools/{id} - 删除测试记录",
            "GET /api/bpmn/config - 获取BPMN配置",
            "GET /api/bpmn/configs - 获取所有BPMN配置版本"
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
