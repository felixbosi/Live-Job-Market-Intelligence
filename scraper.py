"""
scraper.py
----------
Pulls live job postings from the free, public Arbeitnow Job Board API
(https://www.arbeitnow.com/api/job-board-api) - no API key required.

This is a REAL, working scraper (tested against the live API). Run it
yourself to build a full dataset (hundreds of rows) before you publish
the project - the repo ships with a small seed sample so the pipeline
runs end-to-end out of the box, but you should regenerate data/jobs_raw.csv
with a fresh pull for your final submission.

Usage:
    python scraper.py                     # pulls all available pages
    python scraper.py --keyword "data"    # keeps only rows matching a keyword
    python scraper.py --max-pages 5       # cap how many pages to pull
"""

import argparse
import csv
import sys
import time
from html import unescape
from html.parser import HTMLParser

import requests

API_URL = "https://www.arbeitnow.com/api/job-board-api"


class _StripTags(HTMLParser):
    """Minimal HTML-to-text stripper so we don't store raw HTML in the CSV."""

    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def text(self):
        return " ".join(" ".join(self.parts).split())


def strip_html(raw_html: str) -> str:
    parser = _StripTags()
    parser.feed(raw_html or "")
    return unescape(parser.text())


def fetch_all_jobs(max_pages: int = 20, pause: float = 0.5):
    """Paginate through the Arbeitnow API and yield raw job dicts."""
    page = 1
    seen_slugs = set()
    while page <= max_pages:
        resp = requests.get(API_URL, params={"page": page}, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        jobs = payload.get("data", [])
        if not jobs:
            break

        new_count = 0
        for job in jobs:
            if job["slug"] in seen_slugs:
                continue
            seen_slugs.add(job["slug"])
            new_count += 1
            yield job

        # Stop once the API starts repeating the same page (some public
        # boards cache aggressively and stop returning new data).
        if new_count == 0:
            break

        page += 1
        time.sleep(pause)


def row_from_job(job: dict) -> dict:
    return {
        "title": job.get("title", "").strip(),
        "company_name": job.get("company_name", "").strip(),
        "location": job.get("location", "").strip(),
        "remote": job.get("remote", False),
        "job_types": "|".join(job.get("job_types", [])),
        "tags": "|".join(job.get("tags", [])),
        "description_text": strip_html(job.get("description", ""))[:2000],
        "url": job.get("url", ""),
        "created_at": job.get("created_at", ""),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--keyword", default=None,
                         help="Only keep jobs whose title/tags contain this keyword (case-insensitive)")
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--out", default="data/jobs_raw.csv")
    args = parser.parse_args()

    rows = []
    for job in fetch_all_jobs(max_pages=args.max_pages):
        row = row_from_job(job)
        if args.keyword:
            kw = args.keyword.lower()
            haystack = f"{row['title']} {row['tags']}".lower()
            if kw not in haystack:
                continue
        rows.append(row)

    if not rows:
        print("No jobs collected - try a different keyword or check your connection.", file=sys.stderr)
        sys.exit(1)

    fieldnames = list(rows[0].keys())
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} jobs to {args.out}")


if __name__ == "__main__":
    main()
