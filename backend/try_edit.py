from sqlalchemy import select

from app.db import SessionLocal
from app.keitaro.client import KeitaroClient
from app.models import OfferStatus, Stream
from app.services import editor
from app.services.sync import sync_campaign

CAMPAIGN_KT_ID = 581
STREAM_KT_ID = 1041
TEST_OFFER_KT_ID = 18004


def show(title, stream):
    print(f"\n== {title} | dirty = {stream.is_dirty}")
    for so in stream.stream_offers:
        print(
            f"  [{so.id}] {so.offer.keitaro_id} {so.status.value:7} "
            f"share={so.share:3} pinned={so.is_pinned} in_kt={so.is_keitaro}"
        )


def reset(db, client):
    sync_campaign(db, client, CAMPAIGN_KT_ID)
    db.expire_all()
    stream = db.scalar(select(Stream).where(Stream.keitaro_id == STREAM_KT_ID))
    sid = stream.id

    editor.cancel_changes(db, sid)
    for so in list(stream.stream_offers):
        if so.is_pinned:
            editor.toggle_pin(db, sid, so.id)
    for so in list(stream.stream_offers):
        if so.offer.keitaro_id == TEST_OFFER_KT_ID and so.status == OfferStatus.ACTIVE:
            editor.remove_offer(db, sid, so.id)
    editor.push_stream(db, client, sid)
    return sid


client = KeitaroClient()
with SessionLocal() as db:
    sid = reset(db, client)
    stream = db.get(Stream, sid)
    show("старт после сброса", stream)

    show("add 18004", editor.add_offer(db, client, sid, TEST_OFFER_KT_ID))
    show("cancel", editor.cancel_changes(db, sid))

    stream = editor.add_offer(db, client, sid, TEST_OFFER_KT_ID)
    show("add 18004 снова", stream)
    show("push", editor.push_stream(db, client, sid))

    first = stream.stream_offers[0]
    show("pin первого", editor.toggle_pin(db, sid, first.id))

    last = stream.stream_offers[-1]
    show("remove 18004", editor.remove_offer(db, sid, last.id))
    show("push", editor.push_stream(db, client, sid))

    show("bring back", editor.bring_back(db, sid, last.id))
    show("push", editor.push_stream(db, client, sid))
client.close()