"""
配置管理模块
"""

import yaml
import os
import platform


def load_config(config_path=None):
    """加载配置"""
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yml')

    if not os.path.isfile(config_path):
        # 如果配置文件不存在，返回默认配置
        return {
            'database': {
                'host': 'localhost',
                'port': 3307,
                'user': 'root',
                'password': '',
                'unix_socket': '/Users/longjinhuang/mysql_3307_data/mysql.sock',
                'database': 'information_schema',
                'pool_name': 'mypool',
                'pool_size': 5
            }
        }

    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            return yaml.safe_load(file)
    except Exception as e:
        raise ValueError(f"加载配置文件失败 {config_path}: {e}")


def get_database_config():
    """获取数据库配置"""
    config = load_config()
    db_config = config['database'].copy()

    # 根据操作系统处理unix_socket配置
    system = platform.system().lower()
    if system != 'darwin':  # macOS
        # 在非macOS系统上移除unix_socket配置
        db_config.pop('unix_socket', None)

    return db_config

def get_myapp_database_config():
    """获取myapp数据库配置"""
    config = load_config()
    db_config = config['myapp_database'].copy()

    # 根据操作系统处理unix_socket配置
    system = platform.system().lower()
    if system != 'darwin':  # macOS
        # 在非macOS系统上移除unix_socket配置
        db_config.pop('unix_socket', None)

    return db_config

def get_service_config():
    """获取服务配置"""
    config = load_config()
    return config.get('service', {})


if __name__ == "__main__":
    # 测试配置加载
    config = get_database_config()
    print("数据库配置:")
    for key, value in config.items():
        print(f"  {key}: {value}")
