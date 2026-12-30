import pytest

from agent_bus.bridge import MemoryBridge, NamespaceLockedError


def test_read_returns_value_and_source_link():
    bridge = MemoryBridge()
    store = {"preference:todo_style": "待办用祈使句、每条带截止日"}
    bridge.bind("dsh-go:/preferences", store)
    view = bridge.read("dsh-go:/preferences", "preference:todo_style")
    assert view.value == "待办用祈使句、每条带截止日"
    assert view.source_link.startswith("dsh-go://pref/")


def test_namespaces_are_isolated():
    bridge = MemoryBridge()
    bridge.bind("dsh-go:/preferences", {"k": "v"})
    bridge.bind("nanomuse:/todos", {"k": "other"})
    assert bridge.read("dsh-go:/preferences", "k").value == "v"
    assert bridge.read("nanomuse:/todos", "k").value == "other"


def test_read_unknown_namespace_is_locked():
    bridge = MemoryBridge()
    with pytest.raises(NamespaceLockedError):
        bridge.read("unknown:/ns", "k")


def test_write_returns_receipt_and_revoke_undoes_it():
    bridge = MemoryBridge()
    todos = {}
    bridge.bind("nanomuse:/todos", todos)
    receipt = bridge.write("nanomuse:/todos", "t1", "买牛奶", "mika://screen/1")
    assert todos["t1"] == "买牛奶"
    assert receipt.revocable is True
    assert bridge.revoke(receipt.id) is True
    assert "t1" not in todos


def test_hub_state_never_leaks_private_values():
    bridge = MemoryBridge()
    bridge.bind("dsh-go:/preferences", {"preference:todo_style": "秘密偏好值XYZ"})
    bridge.bind("nanomuse:/todos", {})
    bridge.read("dsh-go:/preferences", "preference:todo_style")
    bridge.write("nanomuse:/todos", "t1", "秘密待办值ABC", "mika://screen/1")
    state = bridge.hub_state()
    serialized = repr(state)
    assert "秘密偏好值XYZ" not in serialized
    assert "秘密待办值ABC" not in serialized
    assert "dsh-go://pref/preference:todo_style" in serialized
