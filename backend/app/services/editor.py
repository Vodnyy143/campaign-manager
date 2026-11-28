from sqlalchemy.orm import Session

from app.keitaro.client import KeitaroClient, KeitaroError
from app.models import Offer, OfferStatus, Stream, StreamOffer

class EditorError(Exception):
    pass


def _get_stream(db: Session, stream_id: int) -> Stream:
    stream = db.get(Stream, stream_id)
    if stream is None:
        raise EditorError(f"Поток {stream_id} не найден")
    return stream


def _get_row(stream: Stream, stream_offer_id: int) -> StreamOffer:
    for so in stream.stream_offers:
        if so.id == stream_offer_id:
            return so
    raise EditorError(f"Оффер {stream_offer_id} не найден в потоке")


def _active(stream: Stream) -> list[StreamOffer]:
    return [so for so in stream.stream_offers if so.status == OfferStatus.ACTIVE]


def recalc_weights(stream: Stream) -> None:
    active = _active(stream)
    pinned = [so for so in active if so.is_pinned]
    free = [so for so in active if not so.is_pinned]
    if not free:
        return

    pinned_sum = sum(so.share for so in pinned)
    if pinned_sum > 100:
        raise EditorError(f"Сумма запиненных долей {pinned_sum}% больше 100%")

    base, extra = divmod(100 - pinned_sum, len(free))
    for i, so in enumerate(free):
        so.share = base + (1 if i >= len(free) - extra else 0)


def add_offer(
        db: Session, client: KeitaroClient, stream_id: int, offer_keitaro_id: int
) -> Stream:
    stream = _get_stream(db, stream_id)

    for so in stream.stream_offers:
        if so.offer.keitaro_id == offer_keitaro_id:
            if so.status == OfferStatus.ACTIVE:
                raise EditorError("Этот оффер уже есть в потоке")
            return bring_back(db, stream_id, so.id)

    offer = db.query(Offer).filter(Offer.keitaro_id == offer_keitaro_id).one_or_none()
    if offer is None:
        try:
            kt_offer = client.get_offer(offer_keitaro_id)
        except KeitaroError as e:
            if e.status_code == 404:
                raise EditorError(f"Оффер {offer_keitaro_id} не найден в Keitaro")
            raise
        offer = Offer(
            keitaro_id=offer_keitaro_id,
            name=kt_offer.get("name") or f"Offer {offer_keitaro_id}",
        )
        db.add(offer)
        db.flush()

    stream.stream_offers.append(
        StreamOffer(
            offer=offer,
            status=OfferStatus.ACTIVE,
            share=0,
            published_share=None,
            is_pinned=False,
            is_keitaro=False,
        )
    )
    stream.has_offers = True
    recalc_weights(stream)
    db.commit()
    return stream


def remove_offer(db: Session, stream_id: int, stream_offer_id: int) -> Stream:
    stream = _get_stream(db, stream_id)
    row = _get_row(stream, stream_offer_id)

    if row.status == OfferStatus.REMOVED:
        raise EditorError("Оффер уже удалён")

    if not row.is_keitaro:
        stream.stream_offers.remove(row)
    else:
        row.status = OfferStatus.REMOVED
        row.share = 0
        row.is_pinned = False

    recalc_weights(stream)
    db.commit()
    return stream


def bring_back(db: Session, stream_id: int, stream_offer_id: int) -> Stream:
    stream = _get_stream(db, stream_id)
    row = _get_row(stream, stream_offer_id)

    if row.status == OfferStatus.ACTIVE:
        raise EditorError("Оффер уже активен")

    row.status = OfferStatus.ACTIVE
    row.is_pinned = False
    recalc_weights(stream)
    db.commit()
    return stream


def toggle_pin(db: Session, stream_id: int, stream_offer_id: int) -> Stream:
    stream = _get_stream(db, stream_id)
    row = _get_row(stream, stream_offer_id)

    if row.status != OfferStatus.ACTIVE:
        raise EditorError("Запинить можно только активный оффер")

    row.is_pinned = not row.is_pinned
    recalc_weights(stream)
    db.commit()
    return stream

def cancel_changes(db: Session, stream_id: int) -> Stream:
    stream = _get_stream(db, stream_id)

    for so in list(stream.stream_offers):
        if so.status == OfferStatus.ACTIVE and not so.is_keitaro:
            stream.stream_offers.remove(so)
        elif so.is_keitaro:
            so.status = OfferStatus.ACTIVE
            so.share = so.published_share or 0

    db.commit()
    return stream


def push_stream(db: Session, client: KeitaroClient, stream_id: int) -> Stream:
    stream = _get_stream(db, stream_id)

    if not stream.is_dirty:
        return stream

    active = _active(stream)
    total = sum(so.share for so in active)
    if active and total != 100:
        raise EditorError(f"Сумма долей {total}%, должно быть 100%")

    payload = {
        "offers": [
            {"offer_id": so.offer.keitaro_id, "share": so.share, "state": "active"}
            for so in active
        ]
    }
    client.update_stream(stream.keitaro_id, payload)

    for so in stream.stream_offers:
        if so.status == OfferStatus.ACTIVE:
            so.is_keitaro = True
            so.published_share = so.share
        else:
            so.is_keitaro = False
            so.published_share = None

    db.commit()
    return stream
