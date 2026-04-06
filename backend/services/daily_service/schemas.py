from pydantic import BaseModel


class DailyItemOut(BaseModel):
    id: str
    category: str
    name: str | None = None
    image_url: str
    color: str | None = None
    material: str | None = None


class DailyOutfitOut(BaseModel):
    outfit: dict  # matches OutfitModel.fromJson on the client
    explanation: str
    confidence_score: float
    improvement_suggestion: str | None = None


class WeatherOut(BaseModel):
    main: dict
    weather: list[dict]
    wind: dict
    name: str = ""
    rain: dict | None = None
    snow: dict | None = None


class DailyResponse(BaseModel):
    outfits: list[DailyOutfitOut]
    weather: dict
    wardrobe_size: int


class ConfirmRequest(BaseModel):
    outfit_id: str


class RejectRequest(BaseModel):
    outfit_id: str


class RejectItemRequest(BaseModel):
    outfit_id: str
    item_id: str
