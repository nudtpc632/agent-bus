import copy
import json
from pathlib import Path

import pytest
from jsonschema import ValidationError

from agent_bus.schema import ADAPTERS_DIR, SCHEMA_PATH, load_adapters, load_schema, validate_adapter

EXPECTED_IDS = {"dsh-go", "mika", "nanomuse"}


def test_schema_file_is_valid_json_schema():
    schema = load_schema()
    assert schema["$schema"].endswith("2020-12/schema")
    assert "schema_version" in schema["required"]


def test_all_three_adapters_validate():
    adapters = load_adapters()
    assert set(adapters) == EXPECTED_IDS
    for adapter in adapters.values():
        assert validate_adapter(adapter) is adapter


def test_adapter_files_are_under_adapters_dir():
    files = sorted(p.name for p in ADAPTERS_DIR.glob("adapter-*.json"))
    assert files == [
        "adapter-dsh-go.json",
        "adapter-mika.json",
        "adapter-nanomuse.json",
    ]


def test_rejects_missing_required_field():
    data = json.loads((ADAPTERS_DIR / "adapter-mika.json").read_text())
    del data["memory"]
    with pytest.raises(ValidationError):
        validate_adapter(data)


def test_rejects_non_bridge_only_access():
    data = json.loads((ADAPTERS_DIR / "adapter-dsh-go.json").read_text())
    data["memory"]["access"] = "read-write"
    with pytest.raises(ValidationError):
        validate_adapter(data)


def test_rejects_unknown_risk():
    data = json.loads((ADAPTERS_DIR / "adapter-nanomuse.json").read_text())
    data["capabilities"][0]["risk"] = "delete"
    with pytest.raises(ValidationError):
        validate_adapter(data)


def test_rejects_additional_top_level_property():
    data = copy.deepcopy(load_adapters()["mika"])
    data["surprise"] = True
    with pytest.raises(ValidationError):
        validate_adapter(data)


def test_rejects_bad_schema_version():
    data = copy.deepcopy(load_adapters()["dsh-go"])
    data["schema_version"] = "0.2"
    with pytest.raises(ValidationError):
        validate_adapter(data)
