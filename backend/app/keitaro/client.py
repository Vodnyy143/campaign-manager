import time
from typing import Any

import httpx

from app.config import settings

IDEMPOTENT_METHODS = {"GET", "PUT", "DELETE"}


class KeitaroError(Exception):
    def __init__(self, status_code: int, body: str):
        super().__init__(f"Keitaro API error {status_code}: {body}")
        self.status_code = status_code
        self.body = body


class KeitaroClient:
    def __init__(self) -> None:
        self._http = httpx.Client(
            base_url=settings.keitaro_base_url,
            headers={
                "Api-Key": settings.keitaro_api_key,
                "Accept-Encoding": "identity",
                "User-Agent": "curl/8.4.0",
                "Accept": "*/*",
            },
            timeout=httpx.Timeout(10.0, read=30.0),
            limits=httpx.Limits(max_keepalive_connections=0),
        )

    def close(self) -> None:
        self._http.close()

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        attempts = 4 if method in IDEMPOTENT_METHODS else 1
        for attempt in range(1, attempts + 1):
            try:
                resp = self._http.request(method, path, **kwargs)
                break
            except httpx.TransportError:
                if attempt == attempts:
                    raise
                time.sleep(1.5 * attempt)

        if resp.status_code >= 400:
            raise KeitaroError(resp.status_code, resp.text)
        return resp.json() if resp.content else None

    def list_offers(self) -> list[dict]:
        return self._request("GET", "/offers")

    def get_offer(self, offer_id: int) -> dict:
        return self._request("GET", f"/offers/{offer_id}")

    def list_groups(self) -> list[dict]:
        return self._request("GET", "/groups", params={"type": "campaigns"})

    def list_domains(self) -> list[dict]:
        return self._request("GET", "/domains")

    def list_traffic_sources(self) -> list[dict]:
        return self._request("GET", "/traffic_sources")

    def list_campaigns(self, offset: int = 0, limit: int = 100) -> list[dict]:
        return self._request("GET", "/campaigns", params={"offset": offset, "limit": limit})

    def get_campaign(self, campaign_id: int) -> dict:
        return self._request("GET", f"/campaigns/{campaign_id}")

    def create_campaign(self, payload: dict) -> dict:
        return self._request("POST", "/campaigns", json=payload)

    def delete_campaign(self, campaign_id: int) -> None:
        self._request("DELETE", f"/campaigns/{campaign_id}")

    def list_campaign_streams(self, campaign_id: int) -> list[dict]:
        return self._request("GET", f"/campaigns/{campaign_id}/streams")

    def get_stream(self, stream_id: int) -> dict:
        return self._request("GET", f"/streams/{stream_id}")

    def create_stream(self, payload: dict) -> dict:
        return self._request("POST", "/streams", json=payload)

    def update_stream(self, stream_id: int, payload: dict) -> dict:
        return self._request("PUT", f"/streams/{stream_id}", json=payload)