from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.repositories import LeadRepository
from app.common.schemas import (
    GroupBy,
    LeadAnalyticsResponse,
    LeadAnalyticsItem,
    LeadRead,
)
import uuid


class AnalyticsService:
    @staticmethod
    async def get_lead_analytics(
        db: AsyncSession,
        affiliate_id: uuid.UUID,
        date_from: date,
        date_to: date,
        group: GroupBy,
    ) -> LeadAnalyticsResponse:
        leads = await LeadRepository.get_by_affiliate_and_date_range(
            db, affiliate_id, date_from, date_to
        )

        analytics_data = {}

        if group == GroupBy.DATE:
            for lead in leads:
                group_val = lead.created_at.date().isoformat()
                if group_val not in analytics_data:
                    analytics_data[group_val] = {"count": 0, "leads": []}
                analytics_data[group_val]["count"] += 1
                analytics_data[group_val]["leads"].append(LeadRead.model_validate(lead))

        elif group == GroupBy.OFFER:
            for lead in leads:
                group_val = str(lead.offer_id)
                if group_val not in analytics_data:
                    analytics_data[group_val] = {"count": 0, "leads": []}
                analytics_data[group_val]["count"] += 1
                analytics_data[group_val]["leads"].append(LeadRead.model_validate(lead))

        # Convert to response format
        response_items = [
            LeadAnalyticsItem(
                group_type=group, group_value=k, count=v["count"], leads=v["leads"]
            )
            for k, v in analytics_data.items()
        ]

        return LeadAnalyticsResponse(data=response_items)


class PhoneValidationService:
    @staticmethod
    def is_valid_for_country(phone: str, country_code: str) -> bool:
        import phonenumbers

        """
        Validates if the given phone number matches the given ISO country code (e.g., 'UA', 'US').
        """
        try:
            # Parse the phone number. We provide country_code as the default region
            # in case the phone number doesn't have a '+' prefix.
            parsed_number = phonenumbers.parse(phone, country_code.upper())

            # Check if it's a valid number and matches the region
            return phonenumbers.is_valid_number_for_region(
                parsed_number, country_code.upper()
            )
        except phonenumbers.NumberParseException:
            return False
