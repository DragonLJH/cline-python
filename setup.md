# 项目环境配置指南

## 环境要求

- Python >= 3.8
- MySQL >= 8.0

## 快速开始

### 1. 克隆项目
```bash
git clone https://github.com/yourusername/cline-python.git
cd cline-python
```

### 2. 创建虚拟环境
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或在 Windows: venv\Scripts\activate
```

### 3. 安装依赖
```bash
pip install -e .[dev]
```

### 4. 配置MySQL数据库
参考 `setup_mysql_connection.md` 配置数据库连接

### 5. 创建数据库表
```bash
mysql -u root -P 3307 -S /path/to/mysql.sock < create_bpmn_tables.sql
mysql -u root -P 3307 -S /path/to/mysql.sock < create_missing_tables.sql
```

### 6. 导入数据
```bash
python src/bpmn_data_import.py
```

### 7. 启动服务
```bash
python src/main.py serve
```

### API文档
- Web 界面: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health
