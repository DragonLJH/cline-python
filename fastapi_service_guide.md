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

### 项目架构

- **数据库层**: MySQL 8.0 with 连接池管理，包含 test_table 和 12 个 BPMN 配置表
- **服务层**: `src/service.py` - 数据库操作封装
- **API 层**: `src/api.py` - FastAPI 接口定义
- **配置管理**: `src/config.py` - 基于 YAML 的配置加载
- **主程序**: `src/main.py` - 服务启动入口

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

## 🎨 BPMN 配置管理 API

在原有 test_table CRUD 操作的基础上，本服务扩展了对 BPMN 配置数据的管理功能，支持从数据库读取完整的配置信息并返回 JSON 格式。

### BPMN 配置数据结构

BPMN 配置在数据库中被分解为 12 个关系表存储：
- `bpmn_configs` - 主配置表
- `bpmn_themes` - 主题UI配置
- `bpmn_fields` - 字段定义
- `bpmn_properties` - 属性配置
- `bpmn_options` - 选择项配置
- `bpmn_behaviors` - 行为配置
- `bpmn_element_types` - 元素类型配置
- `bpmn_element_fields` - 元素字段关联
- `bpmn_element_attr_order` - 元素属性顺序
- `bpmn_i18n` - 国际化配置
- `bpmn_i18n_messages` - 国际化消息
- `bpmn_debug` - 调试配置

### API 接口

#### 获取BPMN配置
```http
GET /api/bpmn/config
GET /api/bpmn/config?config_id={id}
```

**功能说明**:
- 获取最新的BPMN配置信息（不指定config_id时）
- 获取指定ID的BPMN配置版本
- 将数据库中的分散数据重组为完整的JSON结构

**请求参数**:
- `config_id` (可选): 配置版本ID，默认返回最新配置

**响应示例**:
```json
{
  "version": "1.0.0",
  "description": "BPMN属性面板配置",
  "theme": {
    "propertyPanelClass": "bpmn-properties-panel",
    "idField": {
      "label": "ID",
      "readOnly": true
    },
    "nameField": {
      "label": "名称",
      "readOnly": false
    },
    "attributeField": {
      "readOnly": false
    },
    "saveButton": {
      "text": "保存",
      "enabled": true
    }
  },
  "fields": {
    "id": {
      "enabled": true,
      "label": "ID",
      "type": "text",
      "readOnly": true
    },
    "name": {
      "enabled": true,
      "label": "名称",
      "type": "text",
      "readOnly": false,
      "placeholder": "输入元素名称"
    },
    "attrs": {
      "enabled": true,
      "label": "属性",
      "properties": {
        "assignee": {
          "type": "text",
          "label": "负责人",
          "placeholder": "输入负责人姓名",
          "defaultValue": "assignee"
        },
        "priority": {
          "type": "select",
          "label": "优先级",
          "options": [
            {"value": "low", "label": "低"},
            {"value": "medium", "label": "中"},
            {"value": "high", "label": "高"},
            {"value": "urgent", "label": "紧急"}
          ],
          "defaultValue": "medium"
        }
      }
    }
  },
  "behaviors": {
    "autoSave": {
      "enabled": false,
      "delay": 1000
    },
    "confirmSave": {
      "enabled": true,
      "title": "确认",
      "message": "确定要保存修改吗？",
      "confirmText": "确定",
      "cancelText": "取消"
    }
  },
  "elementTypes": {
    "bpmn:StartEvent": {
      "enabled": true,
      "fields": ["id", "name"]
    },
    "bpmn:UserTask": {
      "enabled": true,
      "fields": ["id", "name", "attrs"],
      "attrOrder": ["assignee", "priority", "description"]
    }
  },
  "i18n": {
    "enabled": true,
    "locale": "zh-CN",
    "messages": {
      "save": "保存",
      "cancel": "取消",
      "confirm": "确认",
      "confirmTitle": "提示",
      "confirmMessage": "确定要保存修改吗？"
    }
  },
  "debug": {
    "enabled": false
  }
}
```

#### 获取配置版本列表
```http
GET /api/bpmn/configs
```

**功能说明**:
- 获取所有可用的BPMN配置版本信息
- 包含版本号、描述和时间戳

**响应示例**:
```json
[
  {
    "id": 3,
    "version": "1.0.0",
    "description": "BPMN属性面板配置",
    "created_at": "2025-11-21T02:44:35",
    "updated_at": "2025-11-21T02:44:35"
  }
]
```

### 测试 BPMN 配置 API

#### 1. 获取当前配置
```bash
curl -X GET http://localhost:8000/api/bpmn/config | jq '.version,.elementTypes.\"bpmn:StartEvent\".enabled'
# "1.0.0"
# true
```

#### 2. 获取指定配置版本
```bash
curl -X GET "http://localhost:8000/api/bpmn/config?config_id=3" | jq '.version'
# "1.0.0"
```

#### 3. 获取配置版本列表
```bash
curl -X GET http://localhost:8000/api/bpmn/configs
# [{"id":3,"version":"1.0.0","description":"BPMN属性面板配置",...}]
```

#### 4. 验证配置完整性
```bash
curl -s http://localhost:8000/api/bpmn/config | python3 -c "
import sys, json
config = json.load(sys.stdin)
checks = {
    'version': config.get('version'),
    'theme': bool(config.get('theme')),
    'fields': len(config.get('fields', {})) > 0,
    'elementTypes': len(config.get('elementTypes', {})) > 0,
    'properties': 'properties' in config.get('fields', {}).get('attrs', {}),
    'options': len(config.get('fields', {}).get('attrs', {}).get('properties', {}).get('priority', {}).get('options', [])) > 0
}
print('=== 配置完整性检查 ===')
for k, v in checks.items():
    status = '✅' if v else '❌'
    print(f'{status} {k}: {v}')
print(f'\n总计: {sum(checks.values())}/{len(checks)} 个检查通过')
"
```

## 🔧 技术特性

- ✅ MySQL 连接池管理
- ✅ 异步 Web API 支持
- ✅ 自动 API 文档生成
- ✅ 请求/响应数据验证
- ✅ 错误处理和状态码
- ✅ Datetime 字段序列化处理
- ✅ RESTful API 设计规范
- ✅ 复杂数据结构重组（BPMN配置）
- ✅ 多版本配置支持
- ✅ JSON 到关系型数据映射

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

## 📊 BPMN 表 CRUD API 详情

BPMN系统提供对所有12个配置表的完整 CRUD 操作，以下是各表的具体接口：

### 1. 主配置表 (bpmn_configs)
- `POST /api/bpmn/configs` - 创建新配置版本
- `GET /api/bpmn/configs/list` - 获取所有配置
- `GET /api/bpmn/configs/{id}` - 获取指定配置
- `PUT /api/bpmn/configs/{id}` - 更新配置
- `DELETE /api/bpmn/configs/{id}` - 删除配置及其关联数据

### 2. 主题配置表 (bpmn_themes)
- `POST /api/bpmn/themes` - 创建主题配置
- `GET /api/bpmn/themes` - 获取所有主题配置
- `GET /api/bpmn/themes/{id}` - 获取指定主题配置
- `PUT /api/bpmn/themes/{id}` - 更新主题配置
- `DELETE /api/bpmn/themes/{id}` - 删除主题配置

### 3. 字段定义表 (bpmn_fields)
- `POST /api/bpmn/fields` - 创建字段定义
- `GET /api/bpmn/fields` - 获取所有字段定义
- `GET /api/bpmn/fields/{id}` - 获取指定字段定义

### 4. 属性配置表 (bpmn_properties)
- `POST /api/bpmn/properties` - 创建属性配置
- `GET /api/bpmn/properties` - 获取所有属性配置

### 5. 选择项表 (bpmn_options)
- `POST /api/bpmn/options` - 创建选择项
- `GET /api/bpmn/options` - 获取所有选择项

### 6. 行为配置表 (bpmn_behaviors)
- `POST /api/bpmn/behaviors` - 创建行为配置

### 7. 元素类型表 (bpmn_element_types)
- `POST /api/bpmn/element-types` - 创建元素类型
- `GET /api/bpmn/element-types` - 获取所有元素类型

### 8. 元素字段关联表 (bpmn_element_fields)
- `POST /api/bpmn/element-fields` - 创建元素字段关联

### 9. 元素属性顺序表 (bpmn_element_attr_order)
- `POST /api/bpmn/element-attr-order` - 创建元素属性顺序

### 10. 国际化配置表 (bpmn_i18n)
- `POST /api/bpmn/i18n` - 创建国际化配置

### 11. 国际化消息表 (bpmn_i18n_messages)
- `POST /api/bpmn/i18n-messages` - 创建国际化消息

### 12. 调试配置表 (bpmn_debug)
- `POST /api/bpmn/debug` - 创建调试配置

### 通用接口
- `GET /api/bpmn/{table_name}` - 获取表的所有记录
- `GET /api/bpmn/{table_name}/{id}` - 获取表记录详情
- `PUT /api/bpmn/{table_name}/{id}` - 更新表记录
- `DELETE /api/bpmn/{table_name}/{id}` - 删除表记录

## 📊 API 接口信息

```http
GET /api/info
```

响应：
```json
{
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
    "GET /api/bpmn/configs - 获取所有BPMN配置版本",
    "BPMN表CRUD操作 - 12个表的完整CRUD接口"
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
