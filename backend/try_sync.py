from app.db import SessionLocal
from app.keitaro.client import KeitaroClient
from app.services.sync import sync_campaign

client = KeitaroClient()
with SessionLocal() as db:
    campaign = sync_campaign(db, client, 581)
    print("Кампания:", campaign.keitaro_id, campaign.name, campaign.alias)
    for s in campaign.streams:
        print(s.keitaro_id, s.name, "has_offers =", s.has_offers, "dirty =", s.is_dirty)
        for so in s.stream_offers:
            print("   ", so.offer.keitaro_id, so.offer.name, so.status.value, so.share, so.is_keitaro)
client.close()