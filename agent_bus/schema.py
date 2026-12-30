"""Adapter 声明的加载与 Schema 校验。"""

from pathlib import Path

from jsonschema import Draft202012Validator, validate as js_validate

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "adapter.schema.json"
ADAPTERS_DIR = ROOT / "adapters"


def load_schema(path: Path = SCHEMA_PATH) -> dict:
    import json

    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_adapter(data: dict, schema: dict | None = None) -> dict:
    """按 Schema 校验一份 Adapter 声明，失败抛 jsonschema.ValidationError。"""
    js_validate(instance=data, schema=schema or load_schema(), cls=Draft202012Validator)
    return data


def validate_adapter_file(path: Path) -> dict:
    import json

    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_adapter(data)


def load_adapters(directory: Path = ADAPTERS_DIR) -> dict[str, dict]:
    """加载目录下全部 adapter-*.json，按 id 索引；加载即校验。"""
    adapters = {}
    for path in sorted(Path(directory).glob("adapter-*.json")):
        decl = validate_adapter_file(path)
        adapters[decl["id"]] = decl
    return adapters
