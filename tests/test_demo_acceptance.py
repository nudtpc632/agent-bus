"""v0.1 唯一验收场景的 4 条验收标准，逐条断言。"""

import json

from agent_bus.bus import Bus
from agent_bus.demo import build_demo_bus, DEMO_UTTERANCE, DEMO_NOTES, PREFERENCE_VALUE


def test_criterion_1_three_independent_adapters_zero_source_change():
    """三个 Adapter 各自独立、零源码改动：全部由声明文件驱动。"""
    bus, _ = build_demo_bus()
    assert set(bus.adapters) == {"dsh-go", "mika", "nanomuse"}
    for aid, decl in bus.adapters.items():
        assert decl["id"] == aid
        assert decl["memory"]["access"] == "bridge-only"


def test_criterion_2_hub_persists_no_private_data():
    """中枢不落盘任何 Agent 私有数据：偏好留在 dsh-Go，待办留在 nanoMuse。"""
    bus, backends = build_demo_bus()
    result = bus.run(DEMO_UTTERANCE, {"meeting_notes": DEMO_NOTES})
    assert result.ok is True
    serialized = json.dumps(bus.hub_state(), ensure_ascii=False)
    assert PREFERENCE_VALUE not in serialized
    assert "提交季度报表" not in serialized
    # 私有数据只存在于各自 Adapter 后端
    assert backends["dsh-go"]["memory"]["preference:todo_style"] == PREFERENCE_VALUE
    assert len(backends["nanomuse"]["memory"]) == 3


def test_criterion_3_all_write_operations_require_confirmation():
    """所有 write/external/payment 操作均经过一次用户确认。"""
    bus, _ = build_demo_bus(confirm=lambda desc: True)
    bus.run(DEMO_UTTERANCE, {"meeting_notes": DEMO_NOTES})
    write_entries = [e for e in bus.timeline if e.risk in ("write", "external", "payment")]
    assert len(write_entries) == 1
    assert write_entries[0].approved is True
    assert write_entries[0].approver == "user"


def test_criterion_3_denied_write_does_not_mutate_adapter():
    bus, backends = build_demo_bus(confirm=lambda desc: False)
    result = bus.run(DEMO_UTTERANCE, {"meeting_notes": DEMO_NOTES})
    assert result.ok is False
    assert backends["nanomuse"]["memory"] == {}


def test_criterion_4_timeline_replay_and_revoke():
    """时间线可完整回放并支持撤销。"""
    bus, backends = build_demo_bus()
    result = bus.run(DEMO_UTTERANCE, {"meeting_notes": DEMO_NOTES})
    entries = bus.timeline
    assert len(entries) == 3
    assert all(e.utterance == DEMO_UTTERANCE for e in entries)
    assert [e.adapter_id for e in entries] == ["dsh-go", "mika", "nanomuse"]
    assert entries[0].source_link.startswith("dsh-go://pref/")
    assert entries[2].status == "executed"
    receipt_id = entries[2].revoke_receipt_id
    assert receipt_id is not None
    assert bus.revoke(receipt_id) is True
    assert backends["nanomuse"]["memory"] == {}
