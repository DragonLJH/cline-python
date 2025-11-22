#!/usr/bin/env python3
"""
BPMN 配置数据录入脚本
将 config/bpmn.json 配置文件的数据录入到 MySQL 数据库
"""

import mysql.connector
from mysql.connector import pooling, Error
import json
import os
import sys

# 动态导入配置
sys.path.append(os.path.dirname(__file__))
from config import get_database_config

def load_bpmn_config():
    """加载 BPMN 配置文件"""
    config_file_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'bpmn.json')
    if not os.path.exists(config_file_path):
        raise FileNotFoundError(f"BPMN 配置文件不存在: {config_file_path}")

    with open(config_file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

def create_connection_pool():
    """创建 MySQL 连接池"""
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

        print("✓ MySQL 连接池创建成功")
        return connection_pool
    except Error as e:
        print(f"✗ 创建连接池失败: {e}")
        raise

def insert_config(cursor, config_data):
    """插入主配置"""
    cursor.execute("""
        INSERT INTO bpmn_configs (version, description)
        VALUES (%s, %s)
    """, (config_data.get('version', '1.0.0'), config_data.get('description', '')))
    return cursor.lastrowid

def insert_theme(cursor, config_id, theme_data):
    """插入主题配置"""
    cursor.execute("""
        INSERT INTO bpmn_themes (
            config_id, property_panel_class, id_field_label, id_field_readonly,
            name_field_label, name_field_readonly, attribute_field_readonly,
            save_button_text, save_button_enabled
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        config_id,
        theme_data.get('propertyPanelClass', ''),
        theme_data.get('idField', {}).get('label', 'ID'),
        theme_data.get('idField', {}).get('readOnly', True),
        theme_data.get('nameField', {}).get('label', '名称'),
        theme_data.get('nameField', {}).get('readOnly', False),
        theme_data.get('attributeField', {}).get('readOnly', False),
        theme_data.get('saveButton', {}).get('text', '保存'),
        theme_data.get('saveButton', {}).get('enabled', True)
    ))

def insert_fields(cursor, config_id, fields_data):
    """插入字段定义"""
    for field_key, field_data in fields_data.items():
        cursor.execute("""
            INSERT INTO bpmn_fields (
                config_id, field_key, enabled, label, type, read_only, placeholder
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            config_id,
            field_key,
            field_data.get('enabled', True),
            field_data.get('label', ''),
            field_data.get('type', 'text'),
            field_data.get('readOnly', False),
            field_data.get('placeholder', '')
        ))

def insert_properties(cursor, config_id, properties_data):
    """插入属性配置"""
    property_ids = {}
    for prop_key, prop_data in properties_data.items():
        cursor.execute("""
            INSERT INTO bpmn_properties (
                config_id, property_key, type, label, placeholder, default_value, textarea_rows
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            config_id,
            prop_key,
            prop_data.get('type', 'text'),
            prop_data.get('label', ''),
            prop_data.get('placeholder', ''),
            prop_data.get('defaultValue', ''),
            prop_data.get('rows', None)
        ))
        property_ids[prop_key] = cursor.lastrowid
    return property_ids

def insert_options(cursor, property_ids, properties_data):
    """插入选择项"""
    for prop_key, prop_data in properties_data.items():
        if prop_data.get('type') == 'select' and 'options' in prop_data:
            prop_id = property_ids[prop_key]
            for i, option in enumerate(prop_data['options']):
                cursor.execute("""
                    INSERT INTO bpmn_options (property_id, value, label, sort_order)
                    VALUES (%s, %s, %s, %s)
                """, (
                    prop_id,
                    option.get('value', ''),
                    option.get('label', ''),
                    i + 1
                ))

def insert_behaviors(cursor, config_id, behaviors_data):
    """插入行为配置"""
    for behavior_key, behavior_data in behaviors_data.items():
        cursor.execute("""
            INSERT INTO bpmn_behaviors (
                config_id, behavior_key, enabled, delay, title, message, confirm_text, cancel_text
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            config_id,
            behavior_key,
            behavior_data.get('enabled', True),
            behavior_data.get('delay', None),
            behavior_data.get('title', ''),
            behavior_data.get('message', ''),
            behavior_data.get('confirmText', ''),
            behavior_data.get('cancelText', '')
        ))

def insert_element_types(connection, config_id, element_types_data, property_ids):
    """插入元素类型配置"""
    cursor = connection.cursor()
    try:
        for element_key, element_data in element_types_data.items():
            # 插入元素类型
            cursor.execute("""
                INSERT INTO bpmn_element_types (config_id, element_key, enabled)
                VALUES (%s, %s, %s)
            """, (
                config_id,
                element_key,
                element_data.get('enabled', True)
            ))
            element_type_id = cursor.lastrowid

            # 插入元素字段关联
            if 'fields' in element_data:
                for i, field_key in enumerate(element_data['fields']):
                    cursor.execute("""
                        INSERT INTO bpmn_element_fields (element_type_id, field_key, sort_order)
                        VALUES (%s, %s, %s)
                    """, (element_type_id, field_key, i + 1))

            # 插入元素属性顺序
            if 'attrOrder' in element_data:
                for i, prop_key in enumerate(element_data['attrOrder']):
                    cursor.execute("""
                        INSERT INTO bpmn_element_attr_order (element_type_id, property_key, sort_order)
                        VALUES (%s, %s, %s)
                    """, (element_type_id, prop_key, i + 1))

        connection.commit()
    except Error as e:
        connection.rollback()
        raise e
    finally:
        cursor.close()

def insert_i18n(cursor, config_id, i18n_data):
    """插入国际化配置"""
    cursor.execute("""
        INSERT INTO bpmn_i18n (config_id, enabled, locale)
        VALUES (%s, %s, %s)
    """, (
        config_id,
        i18n_data.get('enabled', True),
        i18n_data.get('locale', 'zh-CN')
    ))
    i18n_id = cursor.lastrowid

    # 插入国际化消息
    if 'messages' in i18n_data:
        for message_key, message_value in i18n_data['messages'].items():
            cursor.execute("""
                INSERT INTO bpmn_i18n_messages (i18n_id, message_key, message_value)
                VALUES (%s, %s, %s)
            """, (i18n_id, message_key, message_value))

    return i18n_id

def insert_debug(cursor, config_id, debug_data):
    """插入调试配置"""
    cursor.execute("""
        INSERT INTO bpmn_debug (config_id, enabled)
        VALUES (%s, %s)
    """, (
        config_id,
        debug_data.get('enabled', False)
    ))

def import_bpmn_data():
    """导入 BPMN 配置数据到数据库"""
    print("开始导入 BPMN 配置数据...")

    try:
        # 1. 加载配置文件
        bpmn_config = load_bpmn_config()
        print("✓ BPMN 配置文件加载成功")

        # 2. 创建连接池
        pool = create_connection_pool()
        connection = pool.get_connection()
        cursor = connection.cursor()

        # 3. 开始事务
        connection.start_transaction()

        try:
            # 4. 插入主配置
            config_id = insert_config(cursor, bpmn_config)
            print(f"✓ 主配置插入成功，ID: {config_id}")

            # 5. 插入主题配置
            if 'theme' in bpmn_config:
                insert_theme(cursor, config_id, bpmn_config['theme'])
                print("✓ 主题配置插入成功")

            # 6. 插入字段定义
            if 'fields' in bpmn_config:
                insert_fields(cursor, config_id, bpmn_config['fields'])
                print("✓ 字段定义插入成功")

                # 插入属性配置
                if 'attrs' in bpmn_config['fields'] and 'properties' in bpmn_config['fields']['attrs']:
                    property_ids = insert_properties(cursor, config_id, bpmn_config['fields']['attrs']['properties'])
                    print("✓ 属性配置插入成功")

                    # 插入选择项
                    insert_options(cursor, property_ids, bpmn_config['fields']['attrs']['properties'])
                    print("✓ 选择项插入成功")

            # 7. 插入行为配置
            if 'behaviors' in bpmn_config:
                insert_behaviors(cursor, config_id, bpmn_config['behaviors'])
                print("✓ 行为配置插入成功")

            # 8. 插入元素类型配置
            if 'elementTypes' in bpmn_config:
                property_ids_local = property_ids if 'property_ids' in locals() else {}
                insert_element_types(connection, config_id, bpmn_config['elementTypes'], property_ids_local)
                print("✓ 元素类型配置插入成功")

            # 9. 插入国际化配置
            if 'i18n' in bpmn_config:
                i18n_id = insert_i18n(cursor, config_id, bpmn_config['i18n'])
                print("✓ 国际化配置插入成功")

            # 10. 插入调试配置
            if 'debug' in bpmn_config:
                insert_debug(cursor, config_id, bpmn_config['debug'])
                print("✓ 调试配置插入成功")

            # 11. 提交事务
            connection.commit()
            print(f"\n✅ BPMN 配置数据导入完成！配置 ID: {config_id}")

        except Exception as e:
            connection.rollback()
            raise e

    except Exception as e:
        print(f"✗ 导入 BPMN 配置数据失败: {e}")
        raise

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

def main():
    """主函数"""
    try:
        import_bpmn_data()
    except Exception as e:
        print(f"\n❌ 执行失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
