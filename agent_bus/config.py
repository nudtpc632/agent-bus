"""真机联调参数覆盖：运行时替换 invoke.endpoint，声明文件与 Schema 不变。"""

import copy
import json
import os

ENV_NAME = "AGENT_BUS_ENDPOINTS"


def load_endpoint_overrides() -> dict[str, str]:
    """从环境变量 AGENT_BUS_ENDPOINTS 读取 {adapter_id: endpoint}。"""
    raw = os.environ.get(ENV_NAME, "").strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"{ENV_NAME} must be a JSON object")
    return data


def apply_endpoint_overrides(adapters: dict, overrides: dict[str, str]) -> dict:
    """深拷贝声明并替换已知 Adapter 的 endpoint，不改动原声明、仍满足 Schema。"""
    result = copy.deepcopy(adapters)
    for adapter_id, endpoint in overrides.items():
        if adapter_id in result:
            result[adapter_id]["invoke"]["endpoint"] = endpoint
    return result
