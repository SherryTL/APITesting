#!/usr/bin/env python3
"""
Crypto.com API 自动化测试运行脚本
"""

import subprocess
import sys
import os
import argparse


def run_tests(test_type, tags=None, format=None):
    """
    运行测试

    Args:
        test_type: 测试类型 ('rest', 'websocket', 'all')
        tags: 要运行的标签
        format: 输出格式
    """

    # 基础命令
    cmd = ["behave"]

    # 添加格式选项
    if format:
        cmd.extend(["-f", format])

    # 添加标签过滤
    if tags:
        cmd.extend(["--tags", tags])

    # 添加要运行的feature文件
    if test_type == "rest":
        cmd.append("features/rest/")
    elif test_type == "websocket":
        cmd.append("features/websocket/")
    elif test_type == "all":
        cmd.append("features/")
    else:
        print(f"未知的测试类型: {test_type}")
        return False

    #添加标签过滤
    if tags:
        cmd.extend(["--tags", tags])

    #配置输出格式
    if format=="allure":
        cmd.extend(["-f", "allure_behave.formatter:AllureFormatter", "-o","allure-result"])
    else:
        cmd.extend(["-f", format])

    print(f"运行命令: {' '.join(cmd)}")

    # 运行测试
    result = subprocess.run(cmd)

    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="运行Crypto.com API自动化测试")
    parser.add_argument("type", choices=["rest", "websocket", "all"],
                        help="测试类型")
    parser.add_argument("--tags", help="运行特定标签的测试")
    parser.add_argument("--format", choices=["pretty", "progress", "json", "junit"],
                        default="pretty", help="输出格式")

    args = parser.parse_args()

    success = run_tests(args.type, args.tags, args.format)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()