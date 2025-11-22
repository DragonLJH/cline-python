# BPMN 数据库设置

## 设置步骤

1. **创建表结构**：`python3 src/main.py`
2. **导入配置数据**：`python3 src/bpmn_data_import.py`
3. **验证导入结果**：
   - 检查 12 个 BPMN 表是否创建成功
   - 验证数据记录数和完整性
   - 测试 CRUD 操作功能

## 数据库表说明

系统创建 12 个规范化表来存储 BPMN 配置：
- `bpmn_configs` - 主配置
- `bpmn_themes` - UI 主题配置
- `bpmn_fields` - 字段定义
- `bpmn_properties` - 属性配置
- `bpmn_options` - 选择项
- `bpmn_behaviors` - 行为配置
- `bpmn_element_types` - 元素类型
- `bpmn_element_fields` - 元素字段关联
- `bpmn_element_attr_order` - 属性顺序
- `bpmn_i18n` - 国际化配置
- `bpmn_i18n_messages` - 翻译消息
- `bpmn_debug` - 调试配置

## 数据区分原则

- **版本隔离**：通过 `config_id` 区分不同配置版本
- **类型分组**：按功能模块存储在对应的表中
- **关系关联**：通过外键保证数据完整性
