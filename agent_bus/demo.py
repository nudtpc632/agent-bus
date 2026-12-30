"""v0.1 唯一验收场景的可运行装配。"""

from .bridge import MemoryBridge
from .bus import Bus
from .policy import ApprovalGate
from .schema import load_adapters

DEMO_UTTERANCE = "按我上次跟 dsh-Go 说的规矩，把这份会议纪要整理成待办存进 nanoMuse。"
PREFERENCE_VALUE = "待办用祈使句、每条带截止日"
DEMO_NOTES = "提交季度报表\n联系供应商确认报价\n更新项目排期"


def build_demo_bus(confirm=None):
    adapters = load_adapters()
    dsh_memory = {"preference:todo_style": PREFERENCE_VALUE}
    mika_memory = {}
    nanomuse_memory = {}
    backends = {
        "dsh-go": {"memory": dsh_memory},
        "mika": {"memory": mika_memory},
        "nanomuse": {"memory": nanomuse_memory},
    }

    bridge = MemoryBridge()
    bridge.bind("dsh-go:/preferences", dsh_memory)
    bridge.bind("mika:/session", mika_memory)
    bridge.bind("nanomuse:/todos", nanomuse_memory)

    def read_preference(ctx, br):
        view = br.read("dsh-go:/preferences", "preference:todo_style")
        ctx["preference"] = view.value
        return {"source_link": view.source_link}

    def screen_read(ctx, br):
        lines = [line.strip() for line in ctx["meeting_notes"].splitlines() if line.strip()]
        ctx["notes"] = lines[:3]
        return {"source_link": "mika://screen/1"}

    def memory_write(ctx, br):
        items = {f"t{i}": line for i, line in enumerate(ctx["notes"], 1)}
        receipt = br.write_batch("nanomuse:/todos", items, "mika://screen/1")
        ctx["collected"].append(f"已按「{ctx['preference']}」写入 {len(items)} 条待办到 nanoMuse")
        return {"source_link": receipt.source_link, "revoke_receipt_id": receipt.id}

    handlers = {
        ("dsh-go", "read_preference"): read_preference,
        ("mika", "screen_read"): screen_read,
        ("nanomuse", "memory_write"): memory_write,
    }
    gate = ApprovalGate(confirm=confirm or (lambda desc: True))
    bus = Bus(adapters, bridge, gate, handlers)
    return bus, backends


def main():
    def confirm(desc):
        answer = input(f"授权 {desc['risk']} 操作 [{desc['adapter']}/{desc['capability']}]? [y/N] ")
        return answer.strip().lower() == "y"

    bus, _ = build_demo_bus(confirm=confirm)
    result = bus.run(DEMO_UTTERANCE, {"meeting_notes": DEMO_NOTES})
    print("回复:", result.reply)
    print("时间线:")
    for entry in result.timeline:
        print(f"  - {entry.adapter_id}/{entry.capability_id} risk={entry.risk} "
              f"status={entry.status} source={entry.source_link} revoke={entry.revoke_receipt_id}")
    print("中枢状态(无私有数据):", bus.hub_state())


if __name__ == "__main__":
    main()
