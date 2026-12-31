"""决策点：intent 用受控标签表，关键词别名可插拔。"""

from agent_bus.router import INTENT_ORDER, parse_intents, plan
from agent_bus.schema import load_adapters


def test_intents_are_controlled_vocabulary():
    assert set(INTENT_ORDER) == {"get_preference", "read_notes", "write_todos"}


def test_custom_keywords_can_extend_matching():
    utterance = "看看刚才的录屏"
    keywords = {
        "get_preference": ("规矩", "偏好", "上次跟"),
        "read_notes": ("会议纪要", "纪要", "截图", "读屏", "录屏"),
        "write_todos": ("待办", "存进", "写入"),
    }
    assert parse_intents(utterance, keywords=keywords) == ["read_notes"]
    assert parse_intents(utterance) == []


def test_plan_with_custom_keywords_routes_new_alias():
    adapters = load_adapters()
    keywords = {
        "get_preference": ("规矩", "偏好", "上次跟"),
        "read_notes": ("会议纪要", "纪要", "截图", "读屏", "录屏"),
        "write_todos": ("待办", "存进", "写入"),
    }
    steps = plan("看看刚才的录屏，整理成待办", adapters, keywords=keywords)
    assert [s.capability_id for s in steps] == ["screen_read", "memory_write"]
