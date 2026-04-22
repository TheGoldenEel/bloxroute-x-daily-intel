from __future__ import annotations

import argparse

from app.pipeline import run_daily_pipeline
from app.scheduler import start_scheduler


def main() -> None:
    parser = argparse.ArgumentParser(description="bloXroute daily X intelligence app")
    parser.add_argument(
        "--mode",
        choices=["run-once", "schedule"],
        default="run-once",
        help="run once immediately or start a daily scheduler",
    )
    args = parser.parse_args()

    if args.mode == "run-once":
        report_path = run_daily_pipeline()
        print(f"Daily pipeline completed. Report written to: {report_path}")
        return
    start_scheduler()


if __name__ == "__main__":
    main()
