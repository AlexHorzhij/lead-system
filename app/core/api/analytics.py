from typing import Annotated
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from app.common.database import get_db
from app.common.auth import get_current_affiliate
from app.common.models import Affiliate
from app.core.services import AnalyticsService
from app.common.schemas import (
    GroupBy,
    LeadAnalyticsResponse,
)

router = APIRouter()


@router.get("/leads", response_model=LeadAnalyticsResponse)
async def get_leads_analytics(
    date_from: Annotated[
        date, Query(description="Start date (YYYY-MM-DD)", examples=["2024-01-01"])
    ],
    date_to: Annotated[
        date, Query(description="End date (YYYY-MM-DD)", examples=["2024-12-31"])
    ],
    group: Annotated[
        GroupBy, Query(description="Grouping criteria: 'date' or 'offer'")
    ],
    current_affiliate: Annotated[Affiliate, Depends(get_current_affiliate)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Returns analytics for the authenticated affiliate.
    Grouped by date or offer.
    """
    return await AnalyticsService.get_lead_analytics(
        db, current_affiliate.id, date_from, date_to, group
    )
