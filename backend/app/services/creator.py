from sqlalchemy.orm import Session

from app.config import settings
from app.keitaro.client import KeitaroClient, KeitaroError
from app.models import Campaign
from app.services.editor import EditorError
from app.services.sync import sync_campaign


def create_campaign(
        db: Session,
        client: KeitaroClient,
        name: str,
        country_code: str,
        offer_keitaro_id: int
) -> Campaign:
    country = country_code.upper()

    try:
        client.get_offer(offer_keitaro_id)
    except KeitaroError as e:
        if e.status_code == 404:
            raise EditorError(f"Оффер {offer_keitaro_id} не найден в Keitaro")
        raise

    kt_campaign = client.create_campaign(
        {
            "name": name,
            "domain_id": settings.keitaro_domain_id,
            "group_id": settings.keitaro_group_id,
            "traffic_source_id": settings.keitaro_source_id,
        }
    )
    campaign_id = kt_campaign["id"]

    try:
        client.create_stream(
            {
                "campaign_id": campaign_id,
                "name": f"Geo {country}",
                "type": "regular",
                "schema": "redirect",
                "action_type": "http",
                "action_payload": "https://google.com",
                "filters": [
                    {"name": "country", "mode": "accept", "payload": [country]}
                ],
            }
        )
        client.create_stream(
            {
                "campaign_id": campaign_id,
                "name": "Офферы",
                "type": "default",
                "schema": "landings",
                "offers": [
                    {"offer_id": offer_keitaro_id, "share": 100, "state": "active"},
                ],
            }
        )
    except Exception:
        try:
            client.delete_campaign(campaign_id)
        except Exception:
            pass
        raise

    campaign = sync_campaign(db, client, campaign_id)
    campaign.country_code = country
    db.commit()
    return campaign