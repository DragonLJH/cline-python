"""
测试主模块
"""
import unittest
from unittest.mock import patch
from io import StringIO
from src.main import main


class TestMain(unittest.TestCase):
    """测试主函数"""

    @patch('sys.stdout', new_callable=StringIO)
    def test_main_output(self, mock_stdout):
        """测试main函数的输出"""
        main()
        output = mock_stdout.getvalue()
        self.assertIn("Hello, Cline Python!", output)
        self.assertIn("这是一个Python项目的示例代码。", output)


if __name__ == '__main__':
    unittest.main()
