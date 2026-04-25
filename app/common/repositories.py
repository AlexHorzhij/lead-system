from datetime import date
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from .models import Affiliate, Lead

class AffiliateRepository:
    @staticmethod
    async def get_by_id(db: AsyncSession, affiliate_id: str) -> Optional[Affiliate]:
        result = await db.execute(select(Affiliate).where(Affiliate.id == affiliate_id))
        return result.scalar_one_or_none()

class LeadRepository:
    @staticmethod
    async def get_by_affiliate_and_date_range(
        db: AsyncSession, affiliate_id: str, date_from: date, date_to: date
    ) -> List[Lead]:
        query = select(Lead).where(
            Lead.affiliate_id == affiliate_id,
            func.date(Lead.created_at) >= date_from,
            func.date(Lead.created_at) <= date_to
        )
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def create(db: AsyncSession, lead_data: Dict[str, Any]) -> Lead:
        new_lead = Lead(**lead_data)
        db.add(new_lead)
        await db.commit()
        await db.refresh(new_lead)
        return new_lead
