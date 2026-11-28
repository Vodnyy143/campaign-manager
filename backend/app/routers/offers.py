from fastapi import APIRouter, Depends, Query

from app.deps import get_client
from app.keitaro.client import KeitaroClient
from app.schemas import OfferSearchOut

router = APIRouter(prefix="/api/offers", tags=["offers"])


@router.get("", response_model=list[OfferSearchOut])
def search_offers(
    q: str = "",
    limit: int = Query(20, ge=1, le=100),
    client: KeitaroClient = Depends(get_client),
):
    offers = client.list_offers()
    q = q.strip().lower()
    if q:
        offers = [
            o for o in offers
            if q in str(o["id"]) or q in (o.get("name") or "").lower()
        ]
    return [{"keitaro_id": o["id"], "name": o.get("name")} for o in offers[:limit]]