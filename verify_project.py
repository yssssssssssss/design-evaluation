#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目结构验证脚本
检查所有必需的文件是否存在，并验证基本的导入关系
"""

import sys
import io
from pathlib import Path

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_files():
    """检查所有必需文件是否存在"""
    required_files = [
        # 配置文件
        "config.yaml",
        "requirements.txt",
        ".gitignore",

        # 核心代码
        "models.py",
        "pipeline.py",
        "main.py",

        # 采集器
        "collectors/__init__.py",
        "collectors/base.py",
        "collectors/jina.py",
        "collectors/web.py",
        "collectors/social.py",

        # 分析器
        "analyzers/__init__.py",
        "analyzers/base.py",
        "analyzers/semantic.py",
        "analyzers/design_strategy.py",

        # LLM
        "llm/__init__.py",
        "llm/base.py",
        "llm/claude.py",

        # 报告器
        "reporters/__init__.py",
        "reporters/base.py",
        "reporters/markdown.py",

        # 存储
        "storage/__init__.py",
        "storage/cache.py",

        # 任务配置
        "tasks/example.yaml",
        "tasks/design-strategy.yaml",

        # 文档
        "README.md",
        "PRD.md",
        "QUICKSTART.md",
        "PROJECT_STRUCTURE.md",
        "PROJECT_SUMMARY.md",
    ]

    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)

    return missing

def check_imports():
    """检查基本的 Python 导入是否正常"""
    try:
        import models
        import pipeline
        print("[OK] 核心模块导入成功")
        return True
    except Exception as e:
        print(f"[FAIL] 导入失败: {e}")
        return False

def main():
    print("=" * 60)
    print("Web Intelligence 项目结构验证")
    print("=" * 60)

    # 检查文件
    print("\n1. 检查必需文件...")
    missing = check_files()

    if missing:
        print(f"[FAIL] 缺少 {len(missing)} 个文件:")
        for f in missing:
            print(f"  - {f}")
        return 1
    else:
        print(f"[OK] 所有必需文件都存在")

    # 检查导入
    print("\n2. 检查 Python 模块导入...")
    if not check_imports():
        return 1

    # 统计
    print("\n" + "=" * 60)
    print("验证结果")
    print("=" * 60)

    py_files = list(Path(".").rglob("*.py"))
    yaml_files = list(Path(".").rglob("*.yaml"))
    md_files = list(Path(".").rglob("*.md"))

    print(f"[OK] Python 文件: {len(py_files)} 个")
    print(f"[OK] YAML 配置: {len(yaml_files)} 个")
    print(f"[OK] 文档文件: {len(md_files)} 个")
    print(f"[OK] 总计: {len(py_files) + len(yaml_files) + len(md_files)} 个文件")

    print("\n" + "=" * 60)
    print("[SUCCESS] 项目结构验证通过！")
    print("=" * 60)

    print("\n下一步:")
    print("1. pip install -r requirements.txt")
    print("2. export ANTHROPIC_API_KEY='your-key'")
    print("3. python main.py tasks/example.yaml")

    return 0

if __name__ == "__main__":
    sys.exit(main())
