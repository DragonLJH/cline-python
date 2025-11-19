# Cline Python

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com/yourusername/cline-python/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

一个示例Python项目，演示了现代Python项目的标准结构和最佳实践。

## 特性

- 📦 使用 `pyproject.toml` 进行现代打包配置
- 🧪 完整的测试套件 (pytest)
- 🎨 代码格式化 (Black)
- 🔍 代码检查 (Ruff)
- 🏗️ 标准化项目结构
- 📖 完整文档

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
│   └── main.py            # 主入口文件
├── tests/                  # 测试目录
│   ├── __init__.py        # 测试包初始化
│   └── test_main.py       # 主模块测试
├── docs/                   # 文档目录
├── .gitignore             # Git 忽略文件
├── pyproject.toml         # 项目配置
├── requirements.txt       # 依赖文件
├── README.md              # 项目说明
└── setup.md               # 搭建指南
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
