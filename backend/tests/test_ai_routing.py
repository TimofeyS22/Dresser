from shared.config.ai_client import get_llm_model, get_model_routing_config


def test_model_routing_config_shape():
    config = get_model_routing_config()
    assert "tiers" in config
    assert "tasks" in config
    assert set(config["tiers"].keys()) == {"cheap", "default", "high_quality"}


def test_get_llm_model_for_explicit_tier():
    model = get_llm_model(tier="cheap")
    assert isinstance(model, str)
    assert model


def test_get_llm_model_for_task():
    model = get_llm_model(task="outfit_generation")
    assert isinstance(model, str)
    assert model
