import pytest

from agent_bus.router import NoRouteError, parse_intents, plan


def test_parse_intents_detects_three_parts_of_demo_utterance():
    utterance = "按我上次跟 dsh-Go 说的规矩，把这份会议纪要整理成待办存进 nanoMuse。"
    intents = parse_intents(utterance)
    assert intents == ["get_preference", "read_notes", "write_todos"]


def test_plan_maps_to_three_adapters_in_order():
    adapters = load_adapters_fixture()
    utterance = "按我上次跟 dsh-Go 说的规矩，把这份会议纪要整理成待办存进 nanoMuse。"
    steps = plan(utterance, adapters)
    assert [(s.adapter_id, s.capability_id) for s in steps] == [
        ("dsh-go", "read_preference"),
        ("mika", "screen_read"),
        ("nanomuse", "memory_write"),
    ]
    assert [s.risk for s in steps] == ["read", "read", "write"]


def test_plan_raises_on_unknown_intent():
    adapters = load_adapters_fixture()
    with pytest.raises(NoRouteError):
        plan("随便说点什么完全不相关的", adapters)


def load_adapters_fixture():
    from agent_bus.schema import load_adapters

    return load_adapters()
