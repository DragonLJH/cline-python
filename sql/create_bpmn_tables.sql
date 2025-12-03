-- BPMN配置数据库表结构
-- 用于存储BPMN属性面板配置信息

-- 使用tools数据库
USE tools;

-- 1. 主配置表 - 存储BPMN配置的基本信息
CREATE TABLE IF NOT EXISTS bpmn_configs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    version VARCHAR(20) NOT NULL COMMENT '配置版本',
    description TEXT COMMENT '配置描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_version (version)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN配置主表';

-- 2. 主题配置表 - 存储UI主题相关配置
CREATE TABLE IF NOT EXISTS bpmn_themes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL COMMENT '关联的配置ID',
    property_panel_class VARCHAR(255) COMMENT '属性面板CSS类名',
    id_field_label VARCHAR(100) DEFAULT 'ID' COMMENT 'ID字段标签',
    id_field_readonly BOOLEAN DEFAULT TRUE COMMENT 'ID字段只读',
    name_field_label VARCHAR(100) DEFAULT '名称' COMMENT '名称字段标签',
    name_field_readonly BOOLEAN DEFAULT FALSE COMMENT '名称字段只读',
    attribute_field_readonly BOOLEAN DEFAULT FALSE COMMENT '属性字段只读',
    save_button_text VARCHAR(100) DEFAULT '保存' COMMENT '保存按钮文本',
    save_button_enabled BOOLEAN DEFAULT TRUE COMMENT '保存按钮启用状态',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    INDEX idx_config_id (config_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN主题配置表';

-- 3. 字段定义表 - 存储字段的基本定义
CREATE TABLE IF NOT EXISTS bpmn_fields (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL COMMENT '关联的配置ID',
    field_key VARCHAR(50) NOT NULL COMMENT '字段键名',
    enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    label VARCHAR(100) COMMENT '字段标签',
    type ENUM('text', 'textarea', 'select') NOT NULL COMMENT '字段类型',
    read_only BOOLEAN DEFAULT FALSE COMMENT '是否只读',
    placeholder TEXT COMMENT '占位符文本',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    UNIQUE KEY uk_config_field (config_id, field_key),
    INDEX idx_config_id (config_id),
    INDEX idx_field_key (field_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN字段定义表';

-- 4. 属性表 - 存储attrs下的具体属性配置
CREATE TABLE IF NOT EXISTS bpmn_properties (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    config_id INT NOT NULL COMMENT '关联的配置ID',
    field_key VARCHAR(50) DEFAULT 'attrs' COMMENT '字段键名（默认为attrs）',
    property_key VARCHAR(50) NOT NULL COMMENT '属性键名',
    type ENUM('text', 'textarea', 'select') NOT NULL COMMENT '属性类型',
    label VARCHAR(100) COMMENT '属性标签',
    placeholder TEXT COMMENT '占位符文本',
    default_value TEXT COMMENT '默认值',
    rows INT NULL COMMENT '文本域行数',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    UNIQUE KEY uk_config_property (config_id, property_key),
    INDEX idx_config_id (config_id),
    INDEX idx_property_key (property_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN属性配置表';

-- 5. 选择项表 - 存储select类型的选项
CREATE TABLE IF NOT EXISTS bpmn_options (
    id INT PRIMARY KEY AUTO_INCREMENT,
    property_id INT NOT NULL COMMENT '关联的属性ID',
    value VARCHAR(50) NOT NULL COMMENT '选项值',
    label VARCHAR(100) COMMENT '选项标签',
    sort_order INT DEFAULT 0 COMMENT '排序顺序',
    FOREIGN KEY (property_id) REFERENCES bpmn_properties(id) ON DELETE CASCADE,
    INDEX idx_property_id (property_id),
    INDEX idx_sort_order (sort_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN选择项表';

-- 6. 元素类型表 - 存储不同BPMN元素的配置
CREATE TABLE IF NOT EXISTS bpmn_element_types (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL COMMENT '关联的配置ID',
    element_key VARCHAR(100) NOT NULL COMMENT '元素类型键名',
    enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    UNIQUE KEY uk_config_element (config_id, element_key),
    INDEX idx_config_id (config_id),
    INDEX idx_element_key (element_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN元素类型表';

-- 7. 元素字段关联表 - 定义元素支持的字段
CREATE TABLE IF NOT EXISTS bpmn_element_fields (
    id INT PRIMARY KEY AUTO_INCREMENT,
    element_type_id INT NOT NULL COMMENT '关联的元素类型ID',
    field_key VARCHAR(50) NOT NULL COMMENT '字段键名',
    sort_order INT DEFAULT 0 COMMENT '排序顺序',
    FOREIGN KEY (element_type_id) REFERENCES bpmn_element_types(id) ON DELETE CASCADE,
    UNIQUE KEY uk_element_field (element_type_id, field_key),
    INDEX idx_element_type_id (element_type_id),
    INDEX idx_sort_order (sort_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN元素字段关联表';

-- 8. 元素属性顺序表 - 定义attrs属性的显示顺序
CREATE TABLE IF NOT EXISTS bpmn_element_attr_order (
    id INT PRIMARY KEY AUTO_INCREMENT,
    element_type_id INT NOT NULL COMMENT '关联的元素类型ID',
    property_key VARCHAR(50) NOT NULL COMMENT '属性键名',
    sort_order INT DEFAULT 0 COMMENT '排序顺序',
    FOREIGN KEY (element_type_id) REFERENCES bpmn_element_types(id) ON DELETE CASCADE,
    UNIQUE KEY uk_element_attr (element_type_id, property_key),
    INDEX idx_element_type_id (element_type_id),
    INDEX idx_sort_order (sort_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN元素属性顺序表';

-- 9. 行为配置表 - 存储autoSave、confirmSave等行为配置
CREATE TABLE IF NOT EXISTS bpmn_behaviors (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL COMMENT '关联的配置ID',
    behavior_key VARCHAR(50) NOT NULL COMMENT '行为键名',
    enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    delay INT COMMENT '延迟时间（毫秒）',
    title VARCHAR(100) COMMENT '标题',
    message TEXT COMMENT '消息内容',
    confirm_text VARCHAR(50) COMMENT '确认按钮文本',
    cancel_text VARCHAR(50) COMMENT '取消按钮文本',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    UNIQUE KEY uk_config_behavior (config_id, behavior_key),
    INDEX idx_config_id (config_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN行为配置表';

-- 10. 国际化配置表 - 存储i18n相关配置
CREATE TABLE IF NOT EXISTS bpmn_i18n (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL COMMENT '关联的配置ID',
    enabled BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    locale VARCHAR(10) DEFAULT 'zh-CN' COMMENT '语言环境',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    INDEX idx_config_id (config_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN国际化配置表';

-- 11. 国际化消息表 - 存储翻译消息
CREATE TABLE IF NOT EXISTS bpmn_i18n_messages (
    id INT PRIMARY KEY AUTO_INCREMENT,
    i18n_id INT NOT NULL COMMENT '关联的i18n配置ID',
    message_key VARCHAR(50) NOT NULL COMMENT '消息键名',
    message_value TEXT COMMENT '消息值',
    FOREIGN KEY (i18n_id) REFERENCES bpmn_i18n(id) ON DELETE CASCADE,
    UNIQUE KEY uk_i18n_message (i18n_id, message_key),
    INDEX idx_i18n_id (i18n_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN国际化消息表';

-- 12. 调试配置表 - 存储debug配置
CREATE TABLE IF NOT EXISTS bpmn_debug (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL COMMENT '关联的配置ID',
    enabled BOOLEAN DEFAULT FALSE COMMENT '是否启用调试',
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    INDEX idx_config_id (config_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='BPMN调试配置表';

-- 插入示例数据说明注释
/*
-- 以下是插入bpmn.json配置数据的示例SQL（可以根据需要执行）：

-- 1. 插入主配置
INSERT INTO bpmn_configs (version, description) VALUES ('1.0.0', 'BPMN属性面板配置');

-- 2. 插入主题配置
INSERT INTO bpmn_themes (config_id, property_panel_class, save_button_text) VALUES (1, 'bpmn-properties-panel', '保存');

-- 3. 插入字段定义
INSERT INTO bpmn_fields (config_id, field_key, label, type, read_only, placeholder) VALUES
(1, 'id', 'ID', 'text', true, null),
(1, 'name', '名称', 'text', false, '输入元素名称');

-- 4. 插入属性配置
INSERT INTO bpmn_properties (config_id, property_key, type, label, placeholder, default_value, rows) VALUES
(1, 'assignee', 'text', '负责人', '输入负责人姓名', 'assignee', null),
(1, 'description', 'textarea', '描述', '输入描述信息', 'description', 3),
(1, 'priority', 'select', '优先级', null, 'medium', null),
(1, 'category', 'select', '分类', null, 'task', null);

-- 5. 插入选择项
-- priority选项
INSERT INTO bpmn_options (property_id, value, label, sort_order) VALUES
(3, 'low', '低', 1),
(3, 'medium', '中', 2),
(3, 'high', '高', 3),
(3, 'urgent', '紧急', 4);

-- category选项
INSERT INTO bpmn_options (property_id, value, label, sort_order) VALUES
(4, 'process', '流程', 1),
(4, 'task', '任务', 2),
(4, 'gateway', '网关', 3),
(4, 'event', '事件', 4);

-- 继续插入其他数据...
*/
