from sqlalchemy import select
from sqlalchemy.orm import Session

from app.keitaro.client import KeitaroClient, KeitaroError
from app.models import Campaign, Offer, OfferStatus, Stream, StreamOffer


def _get_or_create_offer(
        db: Session, client: KeitaroClient, keitaro_id: int, cache: dict[int, Offer]
) -> Offer:
    offer = cache.get(keitaro_id)
    if offer is not None:
        return offer

    offer = db.scalar(select(Offer).where(Offer.keitaro_id == keitaro_id))
    if offer is None:
        try:
            name = client.get_offer(keitaro_id).get("name") or f"Offer {keitaro_id}"
        except KeitaroError:
            name = f"Offer {keitaro_id}"
        offer = Offer(keitaro_id=keitaro_id, name=name)
        db.add(offer)
        db.flush()

    cache[keitaro_id] = offer
    return offer


def _sync_stream_offers(
        db: Session,
        client: KeitaroClient,
        stream: Stream,
        kt_offers: list[dict],
        cache: dict[int, Offer],
) -> None:
    kt_by_offer = {o["offer_id"]: o for o in kt_offers}
    rows = {so.offer.keitaro_id: so for so in stream.stream_offers}

    for kid, kt in kt_by_offer.items():
        share = kt["share"]
        row = rows.get(kid)

        if row is None:
            offer = _get_or_create_offer(db, client, kid, cache)
            db.add(
                StreamOffer(
                    stream_id=stream.id,
                    offer_id=offer.id,
                    status=OfferStatus.ACTIVE,
                    share=share,
                    published_share=share,
                    is_keitaro=True,
                )
            )
            continue

        if row.status == OfferStatus.REMOVED and row.is_keitaro:
            row.published_share = share
            continue

        if row.status == OfferStatus.REMOVED:
            row.status = OfferStatus.ACTIVE
            row.share = share
        elif row.share == row.published_share:
            row.share = share

        row.is_keitaro = True
        row.published_share = share

    for kid, row in rows.items():
        if kid in kt_by_offer:
            continue
        if row.is_keitaro:
            row.status = OfferStatus.REMOVED
            row.share = 0
            row.is_keitaro = False
            row.published_share = None


def sync_campaign(db: Session, client: KeitaroClient, keitaro_campaign_id: int) -> Campaign:
    kt_campaign = client.get_campaign(keitaro_campaign_id)
    kt_streams = client.list_campaign_streams(keitaro_campaign_id)

    campaign = db.scalar(
        select(Campaign).where(Campaign.keitaro_id == keitaro_campaign_id)
    )
    if campaign is None:
        campaign = Campaign(keitaro_id=keitaro_campaign_id, name=kt_campaign["name"])
        db.add(campaign)
    campaign.name = kt_campaign["name"]
    campaign.alias = kt_campaign.get("alias")
    db.flush()

    existing = {s.keitaro_id: s for s in campaign.streams}
    cache: dict[int, Offer] = {}
    seen: set[int] = set()

    for raw in kt_streams:
        seen.add(raw["id"])
        kt_offers = raw.get("offers") or []

        stream = existing.get(raw["id"])
        if stream is None:
            stream = Stream(
                keitaro_id=raw["id"],
                campaign_id=campaign.id,
                name=raw["name"],
                position=raw.get("position", 0),
            )
            db.add(stream)
            db.flush()
        else:
            stream.name = raw["name"]
            stream.position = raw.get("position", 0)

        _sync_stream_offers(db, client, stream, kt_offers, cache)
        db.flush()
        db.refresh(stream)
        stream.has_offers = bool(kt_offers) or bool(stream.stream_offers)

    for kid, stream in existing.items():
        if kid not in seen:
            db.delete(stream)

    db.commit()
    db.refresh(campaign)
    return campaign