"""Lightweight A/B testing framework based on user_id hash."""

from __future__ import annotations

import hashlib
import uuid


def get_variant(user_id: uuid.UUID, experiment: str, variants: int = 2) -> int:
    """Deterministic variant assignment based on user_id and experiment name.

    Returns an integer in [0, variants) that is stable for a given user+experiment pair.
    """
    key = f"{user_id}:{experiment}"
    digest = hashlib.sha256(key.encode()).hexdigest()
    return int(digest, 16) % variants


def get_variant_name(user_id: uuid.UUID, experiment: str, names: list[str]) -> str:
    idx = get_variant(user_id, experiment, len(names))
    return names[idx]


EXPERIMENTS = {
    "feed_ranking_weights": {
        "description": "Test affinity vs profile_match weights in feed ranking",
        "variants": ["control", "profile_heavy"],
    },
    "morning_push_style": {
        "description": "Test morning push notification copy",
        "variants": ["wardrobe_first", "outfit_first"],
    },
    "shop_look_position": {
        "description": "Shop-the-look section above or below items",
        "variants": ["above_items", "below_items"],
    },
}
