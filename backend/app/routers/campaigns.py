from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.deps import get_client
from app.keitaro.client import KeitaroClient
from app.models import Campaign, Stream, StreamOffer
from app.schemas import CampaignCreate, CampaignOut
from app.services import creator
from app.services.sync import sync_campaign


router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])

_LOAD = selectinload(Campaign.streams).selectinload(Stream.stream_offers).selectinload(StreamOffer.offer)


@router.get("", response_model=list[CampaignOut])
def list_campaigns(db: Session = Depends(get_db)):
    stmt = select(Campaign).options(_LOAD).order_by(Campaign.id.desc())
    return db.scalars(stmt).all()


@router.get("/{keitaro_id}", response_model=CampaignOut)
def get_campaign(keitaro_id: int, db: Session = Depends(get_db)):
    stmt = select(Campaign).options(_LOAD).where(Campaign.keitaro_id == keitaro_id)
    campaign = db.scalar(stmt)
    if campaign is None:
        raise HTTPException(404, "Кампания не найдена. Сначала сделай Fetch Streams")
    return campaign


@router.post("", response_model=CampaignOut, status_code=201)
def create_campaign(
        body:CampaignCreate,
        db: Session = Depends(get_db),
        client: KeitaroClient = Depends(get_client),
):
    return creator.create_campaign(db, client, body.name, body.country_code, body.offer_id)


@router.post("/{keitaro_id}/fetch", response_model=CampaignOut)
def fetch_streams(
        keitaro_id: int,
        db: Session = Depends(get_db),
        client: KeitaroClient = Depends(get_client),
):
    return sync_campaign(db, client, keitaro_id)