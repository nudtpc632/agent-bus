"""决策点：撤销粒度 = 单条回执（一次写入一个回执，可独立撤销）。"""

from agent_bus.demo import DEMO_NOTES, DEMO_UTTERANCE, build_demo_bus
from agent_bus.bridge import MemoryBridge


def test_two_writes_have_independent_receipts():
    bridge = MemoryBridge()
    todos = {}
    bridge.bind("nanomuse:/todos", todos)
    r1 = bridge.write_batch("nanomuse:/todos", {"t1": "A"}, "mika://screen/1")
    r2 = bridge.write_batch("nanomuse:/todos", {"t2": "B"}, "mika://screen/2")
    assert bridge.revoke(r1.id) is True
    assert todos == {"t2": "B"}
    assert bridge.revoke(r2.id) is True
    assert todos == {}


def test_demo_revoke_undoes_only_that_write():
    bus, backends = build_demo_bus()
    bus.run(DEMO_UTTERANCE, {"meeting_notes": DEMO_NOTES})
    receipt_id = bus.timeline[-1].revoke_receipt_id
    assert bus.revoke(receipt_id) is True
    assert backends["nanomuse"]["memory"] == {}
