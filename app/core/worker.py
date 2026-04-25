import asyncio
import json
import logging
import signal
from app.common.database import AsyncSessionLocal
from app.common.redis_client import redis_manager
from app.common.config import settings
from app.common.repositories import LeadRepository
from app.core.services import PhoneValidationService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker")

stop_worker = False


def handle_exit(sig, frame):
    global stop_worker
    logger.info("Stopping worker...")
    stop_worker = True


signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)


async def process_leads():
    global stop_worker

    logger.info("Worker started. Connecting to Redis...")
    redis = await redis_manager.connect()

    while not stop_worker:
        try:
            # BLPOP blocks until an item is available in the queue
            # Timeout of 1 second to allow checking stop_worker flag
            result = await redis.blpop(settings.LEAD_QUEUE_NAME, timeout=1)

            if result:
                _, data_str = result
                lead_data = json.loads(data_str)

                # Deduplication check
                # Key: lead:dedup:phone:offer:affiliate
                dedup_key = f"lead:dedup:{lead_data['phone']}:{lead_data['offer_id']}:{lead_data['affiliate_id']}"

                # Try to set the key if it doesn't exist (NX) with an expiration (EX)
                is_unique = await redis.set(
                    dedup_key, "1", ex=settings.DEDUPLICATION_EXPIRE_SECONDS, nx=True
                )

                if not is_unique:
                    logger.info(
                        f"Duplicate lead detected within {settings.DEDUPLICATION_EXPIRE_SECONDS} minutes: {dedup_key}. Skipping."
                    )
                    continue

                # Phone/Country validation check
                is_phone_valid = PhoneValidationService.is_valid_for_country(
                    lead_data["phone"], lead_data["country"]
                )
                if not is_phone_valid:
                    logger.warning(
                        f"Validation Warning: Phone {lead_data['phone']} does not match country code {lead_data['country']} for lead {lead_data['name']}."
                    )

                # Save to database
                try:
                    async with AsyncSessionLocal() as db:
                        new_lead = await LeadRepository.create(
                            db,
                            {
                                "name": lead_data["name"],
                                "phone": lead_data["phone"],
                                "country": lead_data["country"],
                                "offer_id": lead_data["offer_id"],
                                "affiliate_id": lead_data["affiliate_id"],
                            },
                        )
                        logger.info(f"Lead saved: {new_lead.name} ({new_lead.phone})")
                except Exception as db_err:
                    logger.error(f"DB Error. Pushing lead to DLQ. Error: {db_err}")
                    # Push to Dead Letter Queue to prevent data loss
                    await redis.rpush(f"{settings.LEAD_QUEUE_NAME}_dlq", data_str)

        except Exception as e:
            logger.error(f"Error processing lead: {e}")
            await asyncio.sleep(1)

    await redis_manager.disconnect()
    logger.info("Worker stopped.")


if __name__ == "__main__":
    asyncio.run(process_leads())
