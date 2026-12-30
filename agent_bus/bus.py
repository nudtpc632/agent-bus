"""中枢编排：意图识别 → 路由 → 授权 → 受控桥接 → 聚合 → 时间线/撤销。"""

from dataclasses import dataclass

from .bridge import MemoryBridge
from .policy import ApprovalGate
from .router import plan


@dataclass(frozen=True)
class TimelineEntry:
    utterance: str
    adapter_id: str
    capability_id: str
    risk: str
    intent: str
    status: str
    approved: bool
    approver: str | None
    source_link: str | None = None
    revoke_receipt_id: str | None = None


@dataclass(frozen=True)
class RunResult:
    ok: bool
    reply: str
    timeline: list[TimelineEntry]


class Bus:
    def __init__(self, adapters: dict, bridge: MemoryBridge, gate: ApprovalGate, handlers: dict):
        self.adapters = adapters
        self.bridge = bridge
        self.gate = gate
        self.handlers = handlers  # (adapter_id, capability_id) -> callable(ctx, bridge) -> dict
        self._timeline: list[TimelineEntry] = []

    @property
    def timeline(self) -> list[TimelineEntry]:
        return list(self._timeline)

    def run(self, utterance: str, context: dict | None = None) -> RunResult:
        ctx = dict(context or {})
        ctx.setdefault("collected", [])
        steps = plan(utterance, self.adapters)
        for step in steps:
            descriptor = {
                "adapter": step.adapter_id,
                "capability": step.capability_id,
                "risk": step.risk,
                "intent": step.intent,
            }
            decision = self.gate.authorize(step.risk, descriptor)
            if not decision.approved:
                self._timeline.append(
                    TimelineEntry(
                        utterance, step.adapter_id, step.capability_id, step.risk,
                        step.intent, "denied", False, None,
                    )
                )
                continue
            handler = self.handlers[(step.adapter_id, step.capability_id)]
            outcome = handler(ctx, self.bridge)
            self._timeline.append(
                TimelineEntry(
                    utterance, step.adapter_id, step.capability_id, step.risk,
                    step.intent, "executed", True, decision.approver,
                    outcome.get("source_link"), outcome.get("revoke_receipt_id"),
                )
            )
        ok = all(e.status == "executed" for e in self._timeline)
        reply = " ".join(ctx["collected"]) if ok else "任务未完成：存在被拒绝或失败的步骤"
        return RunResult(ok=ok, reply=reply, timeline=self.timeline)

    def revoke(self, receipt_id: str) -> bool:
        return self.bridge.revoke(receipt_id)

    def hub_state(self) -> dict:
        return self.bridge.hub_state()
