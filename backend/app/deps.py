from collections.abc import Generator

from app.keitaro.client import KeitaroClient


def get_client() -> Generator[KeitaroClient, None, None]:
    client = KeitaroClient()
    try:
        yield client
    finally:
        client.close()