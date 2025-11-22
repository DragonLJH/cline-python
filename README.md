# FastAPI BPMN 配置管理系统

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com/yourusername/cline-python/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-blue)](https://fastapi.tiangolo.com/)

基于 FastAPI 和 MySQL 的 BPMN 配置管理系统，支持动态管理和版本控制。

## 特性

- 🚀 **FastAPI 框架**: 现代化、高性能的异步 Web 服务
- 🎨 **BPMN 配置管理**: 完整的业务流程模型配置支持
- 🗄️ **MySQL 数据库**: 关系型数据存储和版本控制
- 🔄 **动态配置**: 从静态JSON转换到数据库驱动的动态配置
- � **API 管理**: 60+ 个 RESTful API 端点
- 🔍 **配置重组**: 智能的数据结构重建和验证

## 安装

### 环境要求

- Python >= 3.8

### 安装步骤

1. 克隆项目：
   ```bash
   git clone https://github.com/yourusername/cline-python.git
   cd cline-python
   ```

2. 创建虚拟环境：
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   # venv\Scripts\activate   # Windows
   ```

3. 安装项目及其开发依赖：
   ```bash
   pip install -e .[dev]
   ```

## 使用

运行主程序：
```bash
python -m src.main
# 或
python src/main.py
```

## 开发

### 运行测试

```bash
# 运行所有测试
pytest

# 运行带覆盖率的测试
pytest --cov=src

# 运行特定测试
pytest tests/test_main.py
```

### 代码格式化

```bash
# 使用 Black 格式化代码
black src/ tests/

# 使用 Ruff 检查代码
ruff check src/ tests/

# 使用 Ruff 修复代码问题
ruff check --fix src/ tests/
```

### 项目结构

```
cline-python/
├── src/                    # 源代码目录
│   ├── __init__.py        # 包初始化
│   ├── main.py            # 主程序入口
│   ├── config.py          # 配置文件加载
│   ├── service.py         # 数据库服务层
│   ├── api.py             # FastAPI路由定义
│   └── bpmn_crud.py       # BPMN配置CRUD操作
├── config/                 # 配置目录
│   └── bpmn.json           # BPMN配置文件
├── tests/                  # 测试目录
│   ├── __init__.py        # 测试包初始化
│   └── test_main.py       # 主模块测试
├── create_bpmn_tables.sql  # BPMN表创建SQL
├── create_missing_tables.sql # 补充表创建SQL
├── src/bpmn_data_import.py # 数据导入脚本
├── bpmn_db_setup_guide.md # 数据库配置指南
├── fastapi_service_guide.md # API服务指南
├── .gitignore             # Git忽略文件
├── pyproject.toml         # 项目配置
├── requirements.txt       # 依赖文件
└── README.md              # 项目说明
```

## 贡献

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目使用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

项目链接: [https://github.com/yourusername/cline-python](https://github.com/yourusername/cline-python)
