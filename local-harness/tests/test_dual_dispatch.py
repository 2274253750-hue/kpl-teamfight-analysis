import subprocess
import unittest
from unittest.mock import patch, MagicMock
import tempfile
import os

# 假设这是你要测试的模块（实际路径需根据项目调整）
from qwen_experiment.dual_review import double_blind_rating

class TestDoubleBlindRating(unittest.TestCase):

    def test_double_blind_rating_with_mocked_subprocess(self):
        # 创建临时目录和文件
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建一个占位图文件
            jpg_path = os.path.join(temp_dir, "placeholder.jpg")
            with open(jpg_path, 'wb') as f:
                f.write(b"fake jpg data")

            # 准备输出目录
            output_dir = temp_dir

            # Mock subprocess.run
            with patch('subprocess.run') as mock_run:
                # 设置 side_effect 为两个不同的结果
                mock_run.side_effect = [
                    subprocess.CalledProcessError(1, ['fake'], stderr='first failed'),
                    subprocess.CompletedProcess([], 0, stdout='second ok', stderr='')
                ]

                # 调用函数
                result = double_blind_rating('08', 'V3', jpg_path, output_dir)

                # 检查调用参数，验证索引5的值
                calls = mock_run.call_args_list
                self.assertEqual(len(calls), 2)
                self.assertEqual(calls[0].args[0][5], '4')  # 第一次调用参数索引5
                self.assertEqual(calls[1].args[0][5], '8')  # 第二次调用参数索引5

if __name__ == '__main__':
    unittest.main()
