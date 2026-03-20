import argparse
import asyncio
import os
from pathlib import Path

import yaml

from models import SourceConfig, TaskConfig
from pipeline import Pipeline


def deep_merge_dict(base: dict, override: dict) -> dict:
    """递归合并配置，后者覆盖前者。"""
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge_dict(merged[key], value)
        else:
            merged[key] = value
    return merged


def resolve_env_values(data):
    """递归解析 ${ENV_VAR} 形式的环境变量。"""
    if isinstance(data, dict):
        return {key: resolve_env_values(value) for key, value in data.items()}
    if isinstance(data, list):
        return [resolve_env_values(item) for item in data]
    if isinstance(data, str) and data.startswith("${") and data.endswith("}"):
        return os.getenv(data[2:-1])
    return data


def load_config(config_path: str = "config.yaml") -> dict:
    """加载全局配置，并自动合并本地私有配置。"""
    config_file = Path(config_path)
    with open(config_file, encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}

    local_config_file = config_file.with_name("config.local.yaml")
    if local_config_file.exists():
        with open(local_config_file, encoding="utf-8") as f:
            local_config = yaml.safe_load(f) or {}
        config = deep_merge_dict(config, local_config)

    return resolve_env_values(config)


def load_task(task_path: str) -> TaskConfig:
    """加载任务配置。"""
    with open(task_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    sources = [SourceConfig(**source) for source in data.pop("sources", [])]
    return TaskConfig(sources=sources, **data)


async def main():
    parser = argparse.ArgumentParser(
        description="Web Intelligence Pipeline - 网页信息采集与分析"
    )
    parser.add_argument("task", help="任务配置文件路径（YAML）")
    parser.add_argument("--config", default="config.yaml", help="全局配置文件")
    parser.add_argument("--no-cache", action="store_true", help="禁用缓存")
    args = parser.parse_args()

    config = load_config(args.config)
    task = load_task(args.task)

    pipeline = Pipeline(config)
    if args.no_cache and pipeline.cache:
        pipeline.cache.clear()

    result = await pipeline.run(task)
    print("\n完成，报告已生成。")
    print(f"   任务: {result.task_name}")
    print(f"   分析类型: {result.analyzer_type}")
    print(f"   有效来源: {result.valid_sources}/{result.sources_count}")


if __name__ == "__main__":
    asyncio.run(main())
