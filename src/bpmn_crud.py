"""
BPMN 数据库 CRUD 操作模块
提供所有 BPMN 配置表的数据库操作功能
"""

import mysql.connector
from mysql.connector import pooling, Error
from fastapi import HTTPException
from typing import List, Optional
from config import get_database_config

# BPMN CRUD 辅助函数
def get_bpmn_connection_pool():
    """获取 BPMN 数据库连接池"""
    db_config = get_database_config()
    # 移除可能冲突的参数
    pool_config = db_config.copy()
    pool_name = pool_config.pop('pool_name', 'bpmn_pool')
    pool_size = pool_config.pop('pool_size', 5)

    return pooling.MySQLConnectionPool(
        pool_name=pool_name,
        pool_size=pool_size,
        **pool_config
    )

def bpmn_crud_create(table_name: str, data: dict) -> dict:
    """通用 BPMN 创建操作"""
    try:
        pool = get_bpmn_connection_pool()
        connection = pool.get_connection()
        cursor = connection.cursor()

        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        values = tuple(data.values())

        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        cursor.execute(sql, values)

        record_id = cursor.lastrowid
        connection.commit()

        cursor.close()
        connection.close()

        return {"id": record_id, "message": "创建成功"}

    except Error as e:
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")

def bpmn_crud_get_all(table_name: str, where_clause: str = "", params: tuple = ()) -> List[dict]:
    """通用 BPMN 获取所有记录"""
    try:
        pool = get_bpmn_connection_pool()
        connection = pool.get_connection()
        cursor = connection.cursor(dictionary=True)

        sql = f"SELECT * FROM {table_name}"
        if where_clause:
            sql += f" WHERE {where_clause}"

        cursor.execute(sql, params)
        results = cursor.fetchall()

        cursor.close()
        connection.close()

        return results

    except Error as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")

def bpmn_crud_get_by_id(table_name: str, record_id: int) -> dict:
    """通用 BPMN 获取单个记录"""
    try:
        pool = get_bpmn_connection_pool()
        connection = pool.get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(f"SELECT * FROM {table_name} WHERE id = %s", (record_id,))
        result = cursor.fetchone()

        cursor.close()
        connection.close()

        if not result:
            raise HTTPException(status_code=404, detail="记录不存在")

        return result

    except HTTPException:
        raise
    except Error as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")

def bpmn_crud_update(table_name: str, record_id: int, data: dict) -> dict:
    """通用 BPMN 更新操作"""
    try:
        pool = get_bpmn_connection_pool()
        connection = pool.get_connection()
        cursor = connection.cursor()

        updates = ', '.join([f"{key} = %s" for key in data.keys()])
        values = tuple(data.values()) + (record_id,)

        sql = f"UPDATE {table_name} SET {updates} WHERE id = %s"
        cursor.execute(sql, values)

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="记录不存在")

        connection.commit()

        cursor.close()
        connection.close()

        return {"message": "更新成功"}

    except HTTPException:
        raise
    except Error as e:
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")

def bpmn_crud_delete(table_name: str, record_id: int) -> dict:
    """通用 BPMN 删除操作"""
    try:
        pool = get_bpmn_connection_pool()
        connection = pool.get_connection()
        cursor = connection.cursor()

        cursor.execute(f"DELETE FROM {table_name} WHERE id = %s", (record_id,))

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="记录不存在")

        connection.commit()

        cursor.close()
        connection.close()

        return {"message": "删除成功"}

    except HTTPException:
        raise
    except Error as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")

# BPMN 配置相关函数
def get_bpmn_config_from_db(config_id: int = None) -> dict:
    """从数据库读取BPMN配置并重组为JSON格式"""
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

        # 如果没有指定config_id，使用最新的配置
        if config_id is None:
            cursor.execute("SELECT MAX(id) as max_id FROM bpmn_configs")
            result = cursor.fetchone()
            if result and result['max_id']:
                config_id = result['max_id']
            else:
                return {"error": "没有找到任何配置"}

        # 1. 获取主配置信息
        cursor.execute("SELECT * FROM bpmn_configs WHERE id = %s", (config_id,))
        config_result = cursor.fetchone()
        if not config_result:
            return {"error": f"未找到配置ID: {config_id}"}

        bpmn_config = {
            "version": config_result['version'],
            "description": config_result['description']
        }

        # 2. 获取主题配置
        cursor.execute("SELECT * FROM bpmn_themes WHERE config_id = %s", (config_id,))
        theme_result = cursor.fetchone()
        if theme_result:
            bpmn_config["theme"] = {
                "propertyPanelClass": theme_result['property_panel_class'],
                "idField": {
                    "label": theme_result['id_field_label'],
                    "readOnly": theme_result['id_field_readonly']
                },
                "nameField": {
                    "label": theme_result['name_field_label'],
                    "readOnly": theme_result['name_field_readonly']
                },
                "attributeField": {
                    "readOnly": theme_result['attribute_field_readonly']
                },
                "saveButton": {
                    "text": theme_result['save_button_text'],
                    "enabled": theme_result['save_button_enabled']
                }
            }

        # 3. 获取字段定义
        cursor.execute("SELECT * FROM bpmn_fields WHERE config_id = %s ORDER BY field_key", (config_id,))
        fields_result = cursor.fetchall()
        if fields_result:
            fields = {}
            for field in fields_result:
                fields[field['field_key']] = {
                    "enabled": field['enabled'],
                    "label": field['label'],
                    "type": field['type'],
                    "readOnly": field['read_only'],
                    "placeholder": field['placeholder']
                }
            bpmn_config["fields"] = fields

        # 4. 获取属性配置和选择项
        cursor.execute("SELECT * FROM bpmn_properties WHERE config_id = %s ORDER BY property_key", (config_id,))
        properties_result = cursor.fetchall()
        if properties_result:
            properties = {}
            for prop in properties_result:
                prop_config = {
                    "type": prop['type'],
                    "label": prop['label'],
                    "placeholder": prop['placeholder'],
                    "defaultValue": prop['default_value']
                }
                if prop['textarea_rows'] is not None:
                    prop_config["rows"] = prop['textarea_rows']

                # 获取选择项（如果存在）
                cursor.execute("""
                    SELECT value, label FROM bpmn_options
                    WHERE property_id = %s ORDER BY sort_order
                """, (prop['id'],))
                options_result = cursor.fetchall()
                if options_result:
                    prop_config["options"] = [{"value": opt['value'], "label": opt['label']} for opt in options_result]

                properties[prop['property_key']] = prop_config

            # 将属性添加到字段的attrs中
            if "fields" in bpmn_config and "attrs" in bpmn_config["fields"]:
                bpmn_config["fields"]["attrs"]["properties"] = properties

        # 5. 获取行为配置
        cursor.execute("SELECT * FROM bpmn_behaviors WHERE config_id = %s", (config_id,))
        behaviors_result = cursor.fetchall()
        if behaviors_result:
            behaviors = {}
            for behavior in behaviors_result:
                behavior_config = {
                    "enabled": behavior['enabled']
                }
                if behavior['delay'] is not None:
                    behavior_config["delay"] = behavior['delay']
                if behavior['title']:
                    behavior_config["title"] = behavior['title']
                if behavior['message']:
                    behavior_config["message"] = behavior['message']
                if behavior['confirm_text']:
                    behavior_config["confirmText"] = behavior['confirm_text']
                if behavior['cancel_text']:
                    behavior_config["cancelText"] = behavior['cancel_text']

                behaviors[behavior['behavior_key']] = behavior_config
            bpmn_config["behaviors"] = behaviors

        # 6. 获取元素类型配置
        cursor.execute("SELECT * FROM bpmn_element_types WHERE config_id = %s ORDER BY element_key", (config_id,))
        element_types_result = cursor.fetchall()
        if element_types_result:
            element_types = {}
            for element in element_types_result:
                element_config = {
                    "enabled": element['enabled']
                }

                # 获取元素的字段
                cursor.execute("""
                    SELECT f.field_key FROM bpmn_element_fields ef
                    JOIN bpmn_fields f ON ef.field_key = f.field_key AND f.config_id = %s
                    WHERE ef.element_type_id = %s ORDER BY ef.sort_order
                """, (config_id, element['id']))
                fields_result = cursor.fetchall()
                if fields_result:
                    element_config["fields"] = [field['field_key'] for field in fields_result]

                # 获取元素的属性顺序
                cursor.execute("""
                    SELECT property_key FROM bpmn_element_attr_order
                    WHERE element_type_id = %s ORDER BY sort_order
                """, (element['id'],))
                attr_order_result = cursor.fetchall()
                if attr_order_result:
                    element_config["attrOrder"] = [attr['property_key'] for attr in attr_order_result]

                element_types[element['element_key']] = element_config
            bpmn_config["elementTypes"] = element_types

        # 7. 获取国际化配置
        cursor.execute("SELECT * FROM bpmn_i18n WHERE config_id = %s", (config_id,))
        i18n_result = cursor.fetchone()
        if i18n_result:
            i18n_config = {
                "enabled": i18n_result['enabled'],
                "locale": i18n_result['locale']
            }

            # 获取国际化消息
            cursor.execute("SELECT message_key, message_value FROM bpmn_i18n_messages WHERE i18n_id = %s", (i18n_result['id'],))
            messages_result = cursor.fetchall()
            if messages_result:
                messages = {msg['message_key']: msg['message_value'] for msg in messages_result}
                i18n_config["messages"] = messages

            bpmn_config["i18n"] = i18n_config

        # 8. 获取调试配置
        cursor.execute("SELECT enabled FROM bpmn_debug WHERE config_id = %s", (config_id,))
        debug_result = cursor.fetchone()
        if debug_result:
            bpmn_config["debug"] = {
                "enabled": debug_result['enabled']
            }

        cursor.close()
        connection.close()

        return bpmn_config

    except Error as e:
        print(f"数据库查询错误: {e}")
        return {"error": f"数据库查询失败: {str(e)}"}
