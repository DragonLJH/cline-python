-- 创建缺失的BPMN配置表

USE tools;

-- 4. 属性表 - 存储attrs下的具体属性配置
CREATE TABLE IF NOT EXISTS bpmn_properties (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id INT NOT NULL,
    field_key VARCHAR(50) DEFAULT 'attrs',
    property_key VARCHAR(50) NOT NULL,
    type ENUM('text', 'textarea', 'select') NOT NULL,
    label VARCHAR(100),
    placeholder TEXT,
    default_value TEXT,
    rows INT,
    FOREIGN KEY (config_id) REFERENCES bpmn_configs(id) ON DELETE CASCADE,
    UNIQUE KEY uk_config_property (config_id, property_key),
    INDEX idx_config_id (config_id),
    INDEX idx_property_key (property_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 选择项表 - 存储select类型的选项
CREATE TABLE IF NOT EXISTS bpmn_options (
    id INT PRIMARY KEY AUTO_INCREMENT,
    property_id INT NOT NULL,
    value VARCHAR(50) NOT NULL,
    label VARCHAR(100),
    sort_order INT DEFAULT 0,
    FOREIGN KEY (property_id) REFERENCES bpmn_properties(id) ON DELETE CASCADE,
    INDEX idx_property_id (property_id),
    INDEX idx_sort_order (sort_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
