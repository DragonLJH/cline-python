"""
测试主模块
"""
import unittest
import os
import sys
from unittest.mock import patch, MagicMock
from io import StringIO

# 添加src路径到系统路径，使测试可以导入src模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.main import main, create_connection_pool, mysql_connection_test, create_schema, create_test_table
from src.config import get_database_config, get_service_config
from src.api import app


class TestDatabaseOperations(unittest.TestCase):
    """测试数据库相关功能"""

    def setUp(self):
        """测试前的准备"""
        self.mock_connection_pool = MagicMock()
        self.mock_connection = MagicMock()
        self.mock_cursor = MagicMock()

    def test_get_database_config(self):
        """测试获取数据库配置"""
        config = get_database_config()
        self.assertIsInstance(config, dict)
        self.assertIn('host', config)
        self.assertIn('port', config)
        self.assertEqual(config['port'], 3307)

    @patch('src.main.get_database_config')
    def test_create_connection_pool_success(self, mock_config):
        """测试连接池创建成功"""
        mock_config.return_value = {
            'host': 'localhost',
            'port': 3307,
            'user': 'root',
            'password': '',
            'unix_socket': '/tmp/mysql.sock',
            'database': 'information_schema',
            'pool_name': 'testpool',
            'pool_size': 5
        }

        with patch('mysql.connector.pooling.MySQLConnectionPool') as mock_pool:
            result = create_connection_pool()
            mock_pool.assert_called_once()
            self.assertIsNotNone(result)

    @patch('src.main.pooling.MySQLConnectionPool', side_effect=Exception("创建失败"))
    def test_create_connection_pool_failure(self, mock_pool):
        """测试连接池创建失败"""
        with self.assertRaises(Exception):
            create_connection_pool()

    @patch('sys.stdout', new_callable=StringIO)
    def test_mysql_connection_test_success(self, mock_stdout):
        """测试连接测试成功"""
        self.mock_connection.is_connected.return_value = True
        self.mock_connection_pool.get_connection.return_value = self.mock_connection
        self.mock_cursor.fetchone.return_value = ('8.0.27',)
        self.mock_connection.cursor.return_value = self.mock_cursor

        result = mysql_connection_test(self.mock_connection_pool)
        self.assertTrue(result)
        output = mock_stdout.getvalue()
        self.assertIn("连接测试成功", output)
        self.assertIn("8.0.27", output)


class TestMain(unittest.TestCase):
    """测试主函数"""

    def setUp(self):
        """测试前的准备"""
        self.mock_connection_pool = MagicMock()

    @patch('src.main.create_connection_pool')
    @patch('src.main.mysql_connection_test')
    @patch('src.main.create_schema')
    @patch('src.main.create_test_table')
    @patch('sys.stdout', new_callable=StringIO)
    def test_main_success(self, mock_stdout, mock_create_table, mock_create_schema, mock_test, mock_create_pool):
        """测试主函数成功执行"""
        mock_create_pool.return_value = self.mock_connection_pool
        mock_test.return_value = True

        main()
        output = mock_stdout.getvalue()
        self.assertIn("开始 MySQL 连接池测试", output)
        self.assertIn("数据库初始化完成", output)

    @patch('src.main.create_connection_pool', side_effect=Exception("连接失败"))
    @patch('sys.stdout', new_callable=StringIO)
    def test_main_failure(self, mock_stdout, mock_create_pool):
        """测试主函数失败执行"""
        main()
        output = mock_stdout.getvalue()
        self.assertIn("开始 MySQL 连接池测试", output)
        self.assertIn("执行失败", output)


if __name__ == '__main__':
    unittest.main()
