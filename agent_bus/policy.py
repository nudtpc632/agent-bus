"""授权策略：由中枢统一治理，Adapter 只声明 risk。"""

from dataclasses import dataclass

CONFIRMATIONS = {"read": 0, "write": 1, "external": 1, "payment": 2}


class PolicyError(ValueError):
    pass


def required_confirmations(risk: str) -> int:
    if risk not in CONFIRMATIONS:
        raise PolicyError(f"unknown risk: {risk}")
    return CONFIRMATIONS[risk]


@dataclass(frozen=True)
class Decision:
    risk: str
    confirmations_needed: int
    approved: bool
    approver: str | None = None
    reason: str | None = None


class ApprovalGate:
    def __init__(self, confirm):
        """confirm(descriptor) -> bool，由宿主（UI/终端）提供确认交互。"""
        self.confirm = confirm

    def authorize(self, risk: str, descriptor: dict) -> Decision:
        needed = required_confirmations(risk)
        for _ in range(needed):
            if not self.confirm(dict(descriptor)):
                return Decision(risk, needed, False, reason="user_rejected")
        if needed == 0:
            return Decision(risk, 0, True, approver="auto")
        return Decision(risk, needed, True, approver="user")
