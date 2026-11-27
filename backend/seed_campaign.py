from app.config import settings
from app.keitaro.client import KeitaroClient

client = KeitaroClient()

offers = client.list_offers()
print("Пример оффера:", offers[0])
offer_ids = [o["id"] for o in offers[:3]]

campaign = client.create_campaign(
    {
        "name": "Test wrapper campaign",
        "domain_id": settings.keitaro_domain_id,
        "group_id": settings.keitaro_group_id,
        "traffic_source_id": settings.keitaro_source_id,
    }
)
print("Кампания:", campaign)
cid = campaign["id"]

client.create_stream(
    {
        "campaign_id": cid,
        "name": "GEO AU",
        "type": "regular",
        "schema": "redirect",
        "action_type": "http",
        "action_payload": "https://google.com",
        "filters": [{"name": "country", "mode": "accept", "payload": ["AU"]}],
    }
)

client.create_stream(
    {
        "campaign_id": cid,
        "name": "Офферы",
        "type": "default",
        "schema": "landings",
        "offers": [
            {"offer_id": offer_ids[0], "share": 33, "state": "active"},
            {"offer_id": offer_ids[1], "share": 33, "state": "active"},
            {"offer_id": offer_ids[2], "share": 34, "state": "active"},
        ]
    }
)

print("Потоки:", client.list_campaign_streams(cid))
print(f"Админка: https://keitaro-for-tests.etolegko.com/admin/#!/campaign.editor/{cid}")
client.close()