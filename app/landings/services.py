import json
from fastapi import HTTPException, status
from fastapi.encoders import jsonable_encoder
from app.common.schemas import LeadCreate
from app.common.models import Affiliate
from app.common.config import settings


class LeadService:
    @staticmethod
    async def accept_lead(
        lead_in: LeadCreate, current_affiliate: Affiliate, redis_client
    ):
        """
        Validates the lead and pushes it to the Redis queue.
        """
        if lead_in.affiliate_id != current_affiliate.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="affiliate_id in request does not match authenticated affiliate",
            )

        lead_json = jsonable_encoder(lead_in)

        try:
            from redis.exceptions import RedisError
            await redis_client.lpush(settings.LEAD_QUEUE_NAME, json.dumps(lead_json))
        except RedisError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Queue service is temporarily unavailable. Please try again later."
            )

        return {"status": "success", "message": "Lead received and queued"}
