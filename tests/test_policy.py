import pytest

from agent_bus.policy import ApprovalGate, PolicyError, required_confirmations


@pytest.mark.parametrize(
    "risk,expected",
    [("read", 0), ("write", 1), ("external", 1), ("payment", 2)],
)
def test_required_confirmations(risk, expected):
    assert required_confirmations(risk) == expected


def test_unknown_risk_raises():
    with pytest.raises(PolicyError):
        required_confirmations("nuke")


def test_read_passes_without_any_confirmation():
    calls = []
    gate = ApprovalGate(confirm=lambda desc: calls.append(desc) or True)
    decision = gate.authorize("read", {"adapter": "dsh-go", "capability": "read_preference"})
    assert decision.approved is True
    assert decision.confirmations_needed == 0
    assert calls == []


def test_write_needs_exactly_one_confirmation():
    calls = []
    gate = ApprovalGate(confirm=lambda desc: calls.append(desc) or True)
    decision = gate.authorize("write", {"adapter": "nanomuse", "capability": "memory_write"})
    assert decision.approved is True
    assert decision.confirmations_needed == 1
    assert len(calls) == 1


def test_write_denied_when_user_rejects():
    gate = ApprovalGate(confirm=lambda desc: False)
    decision = gate.authorize("write", {"adapter": "nanomuse", "capability": "memory_write"})
    assert decision.approved is False
    assert decision.reason == "user_rejected"


def test_payment_needs_two_confirmations_and_any_rejection_denies():
    answers = iter([True, False])
    gate = ApprovalGate(confirm=lambda desc: next(answers))
    decision = gate.authorize("payment", {"adapter": "pay", "capability": "charge"})
    assert decision.approved is False
    assert decision.confirmations_needed == 2
