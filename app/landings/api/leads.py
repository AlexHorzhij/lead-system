from typing import Annotated
from fastapi import APIRouter, Depends

from app.common.auth import get_current_affiliate
from app.common.models import Affiliate
from app.common.redis_client import get_redis
from app.common.schemas import LeadCreate
from app.landings.services import LeadService

router = APIRouter()


@router.post("/lead")
async def create_lead(
    lead_in: LeadCreate,
    current_affiliate: Annotated[Affiliate, Depends(get_current_affiliate)],
    redis_client=Depends(get_redis),
):
    """
    Accepts a lead from a landing page.
    Validates that the affiliate_id in the request matches the authenticated affiliate.
    """
    return await LeadService.accept_lead(lead_in, current_affiliate, redis_client)
