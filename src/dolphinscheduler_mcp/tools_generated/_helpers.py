"""新补工具的公共辅助函数（文件名以下划线开头，不会被当作工具模块加载）。"""

import json
from typing import Any


def parse_json_arg(value: str, arg_name: str) -> Any:
    """把 JSON 字符串解析为对象，非法时抛出明确错误。"""
    if value is None or value == "":
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError as e:
        raise ValueError(f"{arg_name} 不是合法 JSON: {e}") from e


def strip_empty(params: dict) -> dict:
    """去掉值为 None / 空字符串的查询参数。"""
    return {k: v for k, v in params.items() if v is not None and v != ""}
