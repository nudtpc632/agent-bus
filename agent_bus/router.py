"""意图识别与路由：按声明的 capability.intent 分派，不硬编码 Adapter。"""

from dataclasses import dataclass

INTENT_KEYWORDS = {
    "get_preference": ("规矩", "偏好", "上次跟"),
    "read_notes": ("会议纪要", "纪要", "截图", "读屏"),
    "write_todos": ("待办", "存进", "写入"),
}

CAPABILITY_MATCH = {
    "get_preference": ("偏好",),
    "read_notes": ("纪要", "屏幕", "截图"),
    "write_todos": ("待办", "个人记忆"),
}

INTENT_ORDER = ("get_preference", "read_notes", "write_todos")


class NoRouteError(LookupError):
    pass


@dataclass(frozen=True)
class Step:
    adapter_id: str
    capability_id: str
    risk: str
    intent: str


def parse_intents(utterance: str, keywords: dict | None = None) -> list[str]:
    table = keywords or INTENT_KEYWORDS
    found = [
        intent
        for intent in INTENT_ORDER
        if any(kw in utterance for kw in table[intent])
    ]
    return found


def _find_capability(intent: str, adapters: dict) -> tuple[str, dict] | None:
    keywords = CAPABILITY_MATCH[intent]
    for adapter_id, decl in adapters.items():
        for cap in decl["capabilities"]:
            if any(kw in cap["intent"] for kw in keywords):
                return adapter_id, cap
    return None


def plan(utterance: str, adapters: dict, keywords: dict | None = None) -> list[Step]:
    intents = parse_intents(utterance, keywords=keywords)
    if not intents:
        raise NoRouteError(f"no intent recognized in: {utterance!r}")
    steps = []
    for intent in intents:
        match = _find_capability(intent, adapters)
        if match is None:
            raise NoRouteError(f"no capability for intent {intent}")
        adapter_id, cap = match
        steps.append(Step(adapter_id, cap["id"], cap["risk"], intent))
    return steps
