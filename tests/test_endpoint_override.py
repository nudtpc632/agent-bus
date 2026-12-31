"""真机联调参数覆盖：只改运行时 invoke.endpoint，不改声明文件、不通过 Schema 之外的字段。"""

from agent_bus.config import apply_endpoint_overrides, load_endpoint_overrides
from agent_bus.schema import load_adapters


def test_load_overrides_empty_by_default(monkeypatch):
    monkeypatch.delenv("AGENT_BUS_ENDPOINTS", raising=False)
    assert load_endpoint_overrides() == {}


def test_load_overrides_from_env(monkeypatch):
    monkeypatch.setenv("AGENT_BUS_ENDPOINTS", '{"dsh-go": "http://10.0.0.2:9000"}')
    assert load_endpoint_overrides() == {"dsh-go": "http://10.0.0.2:9000"}


def test_apply_overrides_changes_endpoint_without_mutating_declaration():
    adapters = load_adapters()
    overridden = apply_endpoint_overrides(adapters, {"dsh-go": "http://127.0.0.1:9999"})
    assert overridden["dsh-go"]["invoke"]["endpoint"] == "http://127.0.0.1:9999"
    assert adapters["dsh-go"]["invoke"]["endpoint"] == "127.0.0.1:8765"
    assert overridden["mika"] == adapters["mika"]
    # 覆盖后仍须通过 Schema 校验
    from agent_bus.schema import validate_adapter

    assert validate_adapter(overridden["dsh-go"]) is overridden["dsh-go"]


def test_unknown_adapter_override_ignored():
    adapters = load_adapters()
    overridden = apply_endpoint_overrides(adapters, {"ghost": "http://x"})
    assert set(overridden) == set(adapters)
