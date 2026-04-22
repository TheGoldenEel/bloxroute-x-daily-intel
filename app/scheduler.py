from __future__ import annotations

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.pipeline import run_daily_pipeline


def start_scheduler() -> None:
    scheduler = BlockingScheduler(timezone=settings.timezone)
    scheduler.add_job(
        run_daily_pipeline,
        CronTrigger(hour=settings.daily_run_hour_utc, minute=0),
        id="daily_x_intel_job",
        replace_existing=True,
    )
    print(
        "Scheduler started. Daily pipeline runs at "
        f"{settings.daily_run_hour_utc:02d}:00 ({settings.timezone})."
    )
    scheduler.start()
