from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from typing import Any

import requests

from app.config import settings


TOPIC_HINTS = {
    "latency": ["latency", "faster", "speed", "ms"],
    "mev": ["mev", "sandwich", "frontrun", "orderflow"],
    "infra_reliability": ["uptime", "downtime", "outage", "reliability"],
    "validators": ["validator", "stake", "epoch"],
    "rpc": ["rpc", "endpoint", "throughput"],
}


@dataclass
class AnalysisResult:
    summary: str
    insights: str


def _topic_counts(tweets: list[dict[str, Any]]) -> Counter:
    counter: Counter = Counter()
    for tweet in tweets:
        text = tweet["text"].lower()
        for topic, words in TOPIC_HINTS.items():
            if any(word in text for word in words):
                counter[topic] += 1
    return counter


def _fallback_summary(tweets: list[dict[str, Any]]) -> AnalysisResult:
    if not tweets:
        return AnalysisResult(
            summary="No tweets were captured in the last 24 hours.",
            insights="No meaningful narrative changes detected.",
        )

    total = len(tweets)
    by_group = Counter(tweet["group_name"] for tweet in tweets)
    topics = _topic_counts(tweets).most_common(5)
    topic_text = ", ".join([f"{name} ({count})" for name, count in topics]) if topics else "no dominant topics"

    summary = (
        f"Captured {total} tweets in the last 24 hours: "
        f"{by_group.get('thought_leader', 0)} from thought leaders and "
        f"{by_group.get('competitor', 0)} from competitors."
    )
    insights = f"Top themes by keyword frequency: {topic_text}."
    return AnalysisResult(summary=summary, insights=insights)


def analyze_tweets(tweets: list[dict[str, Any]]) -> AnalysisResult:
    if not settings.openai_api_key:
        return _fallback_summary(tweets)

    payload = {
        "model": settings.openai_model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a crypto infra analyst. Return strict JSON with keys: "
                    "summary and insights. Be concise, factual, and tie points to patterns."
                ),
            },
            {
                "role": "user",
                "content": json.dumps({"tweets": tweets[:300]}, ensure_ascii=True),
            },
        ],
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    result = json.loads(content)
    return AnalysisResult(summary=result["summary"], insights=result["insights"])
