import pytest

from shared.config.prompt_registry import get_prompt_registry_config, get_prompt_template


def test_prompt_registry_config_contains_tasks():
    config = get_prompt_registry_config()
    assert "active_versions" in config
    assert "available_versions" in config
    assert "outfit_generation" in config["available_versions"]
    assert "stylist_chat" in config["available_versions"]


def test_prompt_template_can_be_resolved():
    template = get_prompt_template("outfit_generation", version="v1")
    assert "{style_labels}" in template


def test_prompt_template_unknown_task_raises():
    with pytest.raises(ValueError):
        get_prompt_template("unknown_task")
