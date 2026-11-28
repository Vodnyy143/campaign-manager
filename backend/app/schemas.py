from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import OfferStatus


class OfferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    keitaro_id: int
    name: str


class StreamOfferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    offer: OfferOut
    status: OfferStatus
    share: int
    is_pinned: bool
    is_dirty: bool


class StreamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    keitaro_id: int
    name: str
    position: int
    has_offers: bool
    is_dirty: bool
    stream_offers: list[StreamOfferOut]


class CampaignOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    keitaro_id: int
    name: str
    alias: str | None
    country_code: str | None
    created_at: datetime
    streams: list[StreamOut]


class CampaignCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    country_code: str = Field(min_length=2, max_length=2)
    offer_id: int = Field(gt=0)

    @field_validator("country_code")
    @classmethod
    def validate_country(cls, v: str) -> str:
        v = v.strip().upper()
        if len(v) != 2 or not v.isalpha():
            raise ValueError("Гео-код: две латинские буквы, например AU")
        return v


class AddOfferIn(BaseModel):
    offer_id: int = Field(gt=0)


class OfferSearchOut(BaseModel):
    keitaro_id: int
    name: str | None