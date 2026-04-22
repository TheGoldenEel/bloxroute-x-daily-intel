from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import requests

from app.config import settings


class XClient:
    BASE_URL = "https://api.x.com/2/tweets/search/recent"

    def __init__(self) -> None:
        self._token = settings.x_bearer_token

    def fetch_recent_tweets(self, handle: str, lookback_hours: int = 24, max_results: int = 50) -> list[dict[str, Any]]:
        if not self._token:
            raise RuntimeError("X_BEARER_TOKEN is not configured.")

        start_time = (datetime.now(timezone.utc) - timedelta(hours=lookback_hours)).isoformat()
        query = f"from:{handle} -is:retweet"

        response = requests.get(
            self.BASE_URL,
            headers={"Authorization": f"Bearer {self._token}"},
            params={
                "query": query,
                "start_time": start_time,
                "max_results": min(max_results, 100),
                "tweet.fields": "created_at,public_metrics",
            },
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        return payload.get("data", [])
