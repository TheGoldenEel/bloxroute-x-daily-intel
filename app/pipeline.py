from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select

from app.accounts import TRACKED_ACCOUNTS
from app.analysis import analyze_tweets
from app.db import Base, SessionLocal, engine
from app.models import DailyBrief, TweetRaw, TweetRecommendation, TrackedAccount
from app.recommendations import recommend_tweets
from app.reporting import render_markdown_report, write_report_file
from app.x_client import XClient


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        existing_handles = {
            row[0]
            for row in db.execute(select(TrackedAccount.handle).where(TrackedAccount.active == 1)).all()
        }
        for account in TRACKED_ACCOUNTS:
            if account["handle"] not in existing_handles:
                db.add(
                    TrackedAccount(
                        handle=account["handle"],
                        group_name=account["group"],
                        active=1,
                    )
                )
        db.commit()


def _ingest_tweets() -> list[dict]:
    client = XClient()
    ingested: list[dict] = []

    if not client._token:
        return ingested

    with SessionLocal() as db:
        accounts = db.execute(select(TrackedAccount).where(TrackedAccount.active == 1)).scalars().all()

        for account in accounts:
            try:
                tweets = client.fetch_recent_tweets(account.handle)
            except Exception:
                continue
            for tweet in tweets:
                tweet_id = tweet["id"]
                already = db.execute(select(TweetRaw.id).where(TweetRaw.tweet_id == tweet_id)).first()
                if already:
                    continue

                metrics = tweet.get("public_metrics", {})
                posted_at = datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00"))
                db.add(
                    TweetRaw(
                        tweet_id=tweet_id,
                        handle=account.handle,
                        group_name=account.group_name,
                        posted_at=posted_at,
                        text=tweet.get("text", ""),
                        likes=metrics.get("like_count", 0),
                        reposts=metrics.get("retweet_count", 0),
                        replies=metrics.get("reply_count", 0),
                        quotes=metrics.get("quote_count", 0),
                        impressions=metrics.get("impression_count", 0),
                    )
                )
                ingested.append(
                    {
                        "tweet_id": tweet_id,
                        "handle": account.handle,
                        "group_name": account.group_name,
                        "text": tweet.get("text", ""),
                        "posted_at": tweet["created_at"],
                        "metrics": metrics,
                    }
                )
        db.commit()
    return ingested


def _load_last_24h_tweets() -> list[dict]:
    min_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=24)

    with SessionLocal() as db:
        rows = db.execute(select(TweetRaw).where(TweetRaw.posted_at >= min_time)).scalars().all()
        return [
            {
                "tweet_id": row.tweet_id,
                "handle": row.handle,
                "group_name": row.group_name,
                "text": row.text,
                "posted_at": row.posted_at.isoformat(),
                "metrics": {
                    "like_count": row.likes,
                    "retweet_count": row.reposts,
                    "reply_count": row.replies,
                    "quote_count": row.quotes,
                    "impression_count": row.impressions,
                },
            }
            for row in rows
        ]


def run_daily_pipeline() -> str:
    init_db()
    _ingest_tweets()
    tweets = _load_last_24h_tweets()

    analysis = analyze_tweets(tweets)
    recs = recommend_tweets(analysis.summary, analysis.insights, tweets)
    report_date = datetime.now(timezone.utc).date().isoformat()

    markdown = render_markdown_report(
        report_date=report_date,
        summary=analysis.summary,
        insights=analysis.insights,
        recommendations=recs,
    )
    report_path = write_report_file(markdown, report_date)

    with SessionLocal() as db:
        db.execute(delete(TweetRecommendation).where(TweetRecommendation.report_date == report_date))
        db.execute(delete(DailyBrief).where(DailyBrief.report_date == report_date))

        db.add(
            DailyBrief(
                report_date=report_date,
                summary_text=analysis.summary,
                insights_text=analysis.insights,
            )
        )
        for idx, rec in enumerate(recs, start=1):
            db.add(
                TweetRecommendation(
                    report_date=report_date,
                    rank=idx,
                    draft_text=rec.get("draft_text", ""),
                    rationale=rec.get("rationale", ""),
                    score=float(rec.get("score", 0.0) or 0.0),
                )
            )
        db.commit()

    return str(report_path)
