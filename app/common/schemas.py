from pydantic import BaseModel, Field, field_validator, ConfigDict
from datetime import datetime
from typing import List
from enum import Enum
from uuid import UUID

class GroupBy(str, Enum):
    DATE = "date"
    OFFER = "offer"

class LeadCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\+?[\d\s\-]{7,20}$')
    country: str = Field(..., min_length=2, max_length=2)
    offer_id: UUID
    affiliate_id: UUID

    @field_validator("country")
    @classmethod
    def validate_country(cls, v: str) -> str:
        if not v.isupper():
            return v.upper()
        return v

class LeadRead(BaseModel):
    id: UUID
    name: str
    phone: str
    country: str
    offer_id: UUID
    affiliate_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LeadAnalyticsItem(BaseModel):
    group_type: GroupBy
    group_value: str
    count: int
    leads: List[LeadRead]

class LeadAnalyticsResponse(BaseModel):
    data: List[LeadAnalyticsItem]

class TokenData(BaseModel):
    affiliate_id: UUID
