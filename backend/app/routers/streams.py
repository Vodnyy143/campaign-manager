from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_client
from app.keitaro.client import KeitaroClient
from app.schemas import AddOfferIn, StreamOut
from app.services import editor

router = APIRouter(prefix="/api/streams", tags=["streams"])


@router.post("/{stream_id}/offers", response_model=StreamOut)
def add_offer(
        stream_id: int,
        body: AddOfferIn,
        db: Session = Depends(get_db),
        client: KeitaroClient = Depends(get_client),
):
    return editor.add_offer(db, client, stream_id, body.offer_id)



@router.delete("/{stream_id}/offers/{stream_offer_id}", response_model=StreamOut)
def remove_offer(stream_id: int, stream_offer_id: int, db: Session = Depends(get_db)):
    return editor.remove_offer(db, stream_id, stream_offer_id)


@router.post("/{stream_id}/offers/{stream_offer_id}/bring-back", response_model=StreamOut)
def bring_back(stream_id: int, stream_offer_id: int, db: Session = Depends(get_db)):
    return editor.bring_back(db, stream_id, stream_offer_id)


@router.post("/{stream_id}/offers/{stream_offer_id}/pin", response_model=StreamOut)
def toggle_pin(stream_id: int, stream_offer_id: int, db: Session = Depends(get_db)):
    return editor.toggle_pin(db, stream_id, stream_offer_id)


@router.post("/{stream_id}/push", response_model=StreamOut)
def push(
    stream_id: int,
    db: Session = Depends(get_db),
    client: KeitaroClient = Depends(get_client),
):
    return editor.push_stream(db, client, stream_id)


@router.post("/{stream_id}/cancel", response_model=StreamOut)
def cancel(stream_id: int, db: Session = Depends(get_db)):
    return editor.cancel_changes(db, stream_id)