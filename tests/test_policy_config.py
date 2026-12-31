"""决策点：授权策略默认表 + 按场景可配置覆盖。"""

import pytest

from agent_bus.policy import ApprovalGate, PolicyError, required_confirmations


def test_default_policy_unchanged():
    assert required_confirmations("read") == 0
    assert required_confirmations("write") == 1
    assert required_confirmations("external") == 1
    assert required_confirmations("payment") == 2


def test_overrides_can_tighten_a_risk():
    calls = []
    gate = ApprovalGate(
        confirm=lambda desc: calls.append(desc) or True,
        policy_overrides={"external": 2},
    )
    decision = gate.authorize("external", {"adapter": "a", "capability": "c"})
    assert decision.approved is True
    assert decision.confirmations_needed == 2
    assert len(calls) == 2


def test_overrides_can_relax_a_risk():
    calls = []
    gate = ApprovalGate(
        confirm=lambda desc: calls.append(desc) or True,
        policy_overrides={"write": 0},
    )
    decision = gate.authorize("write", {"adapter": "a", "capability": "c"})
    assert decision.approved is True
    assert decision.confirmations_needed == 0
    assert calls == []


def test_unknown_risk_in_overrides_rejected():
    with pytest.raises(PolicyError):
        ApprovalGate(confirm=lambda d: True, policy_overrides={"nuke": 1})


def test_negative_confirmations_rejected():
    with pytest.raises(PolicyError):
        ApprovalGate(confirm=lambda d: True, policy_overrides={"write": -1})
