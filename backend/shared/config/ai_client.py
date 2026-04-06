from openai import AsyncOpenAI

from shared.config.settings import settings

VALID_TIERS = {"cheap", "default", "high_quality", "vision"}
TASK_TIERS = {
    "outfit_generation": "high_quality",
    "stylist_chat": "default",
    "outfit_analysis": "vision",
}


def get_llm_client() -> AsyncOpenAI:
    """Return OpenAI-compatible async client for configured LLM provider."""
    api_key = settings.AI_API_KEY or settings.GIGACHAT_API_KEY
    base_url = settings.AI_API_URL or settings.GIGACHAT_API_URL
    return AsyncOpenAI(api_key=api_key, base_url=base_url)


def get_vision_client() -> AsyncOpenAI:
    """Return client configured for vision/multimodal models.

    Uses dedicated VISION_* settings if set, otherwise falls back to
    the default AI client (works if the provider supports vision models).
    """
    api_key = settings.VISION_API_KEY or settings.AI_API_KEY or settings.GIGACHAT_API_KEY
    base_url = settings.VISION_API_URL or settings.AI_API_URL or settings.GIGACHAT_API_URL
    return AsyncOpenAI(api_key=api_key, base_url=base_url)


def get_task_tier(task: str | None = None) -> str:
    if not task:
        return _normalize_tier(settings.AI_ROUTING_DEFAULT_TIER)
    if task == "outfit_generation":
        return _normalize_tier(settings.AI_TASK_OUTFIT_TIER)
    if task == "stylist_chat":
        return _normalize_tier(settings.AI_TASK_STYLIST_CHAT_TIER)
    if task == "outfit_analysis":
        return "vision"
    return _normalize_tier(TASK_TIERS.get(task) or settings.AI_ROUTING_DEFAULT_TIER)


def get_model_for_tier(tier: str) -> str:
    resolved_tier = _normalize_tier(tier)
    if resolved_tier == "cheap":
        return settings.AI_TIER_CHEAP_MODEL or settings.AI_MODEL or "GigaChat"
    if resolved_tier == "high_quality":
        return settings.AI_TIER_HIGH_QUALITY_MODEL or settings.AI_MODEL or "GigaChat"
    if resolved_tier == "vision":
        return settings.VISION_MODEL or "Qwen/Qwen2.5-VL-7B-Instruct"
    return settings.AI_TIER_DEFAULT_MODEL or settings.AI_MODEL or "GigaChat"


def get_llm_model(task: str | None = None, tier: str | None = None) -> str:
    """Return routed model name for chat/completions requests."""
    if tier:
        return get_model_for_tier(tier)
    return get_model_for_tier(get_task_tier(task))


def get_vision_model() -> str:
    """Return the configured vision / multimodal model name."""
    return get_model_for_tier("vision")


def get_model_routing_config() -> dict:
    return {
        "default_tier": _normalize_tier(settings.AI_ROUTING_DEFAULT_TIER),
        "tiers": {
            "cheap": get_model_for_tier("cheap"),
            "default": get_model_for_tier("default"),
            "high_quality": get_model_for_tier("high_quality"),
            "vision": get_model_for_tier("vision"),
        },
        "tasks": {
            "outfit_generation": get_task_tier("outfit_generation"),
            "stylist_chat": get_task_tier("stylist_chat"),
            "outfit_analysis": get_task_tier("outfit_analysis"),
        },
    }


def _normalize_tier(value: str | None) -> str:
    candidate = (value or "default").strip().lower()
    return candidate if candidate in VALID_TIERS else "default"
