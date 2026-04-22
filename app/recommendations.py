from __future__ import annotations

import json
from typing import Any

import requests

from app.config import settings


def _fallback_recommendations(insights: str) -> list[dict[str, Any]]:
    return [
        {
            "draft_text": "Infra conversations today center on reliability and speed. bloXroute helps teams reduce propagation latency without changing core stack.",
            "rationale": f"Aligned with today's themes: {insights}",
            "score": 0.72,
        },
        {
            "draft_text": "When networks get noisy, consistency wins. bloXroute is built for predictable low-latency transaction distribution across infra environments.",
            "rationale": "Positions bloXroute as neutral performance infrastructure.",
            "score": 0.69,
        },
        {
            "draft_text": "Across Solana infra discourse, teams are prioritizing throughput plus reliability. bloXroute is designed to support both with production-grade networking.",
            "rationale": "Bridges thought-leader and competitor narratives.",
            "score": 0.67,
        },
        {
            "draft_text": "Fast is useful. Fast and resilient is strategic. bloXroute focuses on network performance that remains dependable under load.",
            "rationale": "Focuses on operational differentiation.",
            "score": 0.65,
        },
        {
            "draft_text": "A lot of builders are discussing infra tradeoffs this week. We think the future is neutral middleware that improves performance for everyone.",
            "rationale": "Signals ecosystem alignment without attacking competitors.",
            "score": 0.63,
        },
    ]


def recommend_tweets(summary: str, insights: str, tweets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not settings.openai_api_key:
        return _fallback_recommendations(insights)

    prompt_payload = {
        "brand": "bloXroute is neutral, high-performance blockchain infrastructure.",
        "summary": summary,
        "insights": insights,
        "tweets": tweets[:200],
        "output_format": {
            "recommendations": [
                {"draft_text": "string", "rationale": "string", "score": "float between 0 and 1"}
            ]
        },
    }

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.openai_model,
            "temperature": 0.4,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You write short, technical, credible X posts. Return strict JSON only. "
                        "Avoid unverifiable claims and avoid competitor attacks."
                    ),
                },
                {"role": "user", "content": json.dumps(prompt_payload, ensure_ascii=True)},
            ],
        },
        timeout=60,
    )
    response.raise_for_status()
    data = json.loads(response.json()["choices"][0]["message"]["content"])
    recs = data.get("recommendations", [])
    return recs[:5] if recs else _fallback_recommendations(insights)
