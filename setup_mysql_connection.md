# MySQL 数据库配置

## 环境要求

- MySQL >= 8.0
- Python >= 3.8

## 配置步骤

1. 安装依赖：`pip install -r requirements.txt`
2. 修改配置文件：更新 `config.yml` 中的数据库连接信息
3. 测试连接：运行 `python3 src/main.py`
4. 创建表：依次执行 `create_bpmn_tables.sql` 和 `create_missing_tables.sql`
5. 导入数据：运行 `python3 src/bpmn_data_import.py`

## 故障排除

- 检查 MySQL 服务状态
- 验证连接参数配置
- 确认数据库权限设置
