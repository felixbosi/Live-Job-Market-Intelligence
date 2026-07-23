"""
clean_data.py
-------------
Cleans the raw scraped job data and produces:
  data/jobs_clean.csv   -> one row per job, analysis-ready
  data/jobs_tags.csv    -> one row per (job, tag) pair, for skill/category counts
"""

import pandas as pd
from datetime import datetime, timezone

RAW_PATH = "data/jobs_raw.csv"
CLEAN_PATH = "data/jobs_clean.csv"
TAGS_PATH = "data/jobs_tags.csv"


def main():
    df = pd.read_csv(RAW_PATH)

    # --- basic cleaning ---
    df["title"] = df["title"].fillna("Unknown").str.strip()
    df["company_name"] = df["company_name"].fillna("Unknown").str.strip()
    df["location"] = df["location"].fillna("Unknown").str.strip()
    df["remote"] = df["remote"].astype(bool)
    df["job_types"] = df["job_types"].fillna("")
    df["tags"] = df["tags"].fillna("")

    # drop exact duplicate postings (same title + company + location)
    before = len(df)
    df = df.drop_duplicates(subset=["title", "company_name", "location"])
    removed = before - len(df)

    # convert unix timestamp -> real date
    df["posted_date"] = pd.to_datetime(df["created_at"], unit="s", utc=True, errors="coerce")
    df["posted_date"] = df["posted_date"].dt.date

    # days since posted (recency)
    today = datetime.now(timezone.utc).date()
    df["days_since_posted"] = df["posted_date"].apply(
        lambda d: (today - d).days if pd.notna(d) else None
    )

    # work arrangement flag, human-readable
    df["work_arrangement"] = df["remote"].map({True: "Remote", False: "On-site / Hybrid"})

    # job id for joining to the tags table
    df = df.reset_index(drop=True)
    df["job_id"] = df.index

    df.to_csv(CLEAN_PATH, index=False)

    # --- explode tags into a long/tidy table (one row per tag per job) ---
    tag_rows = []
    for _, row in df.iterrows():
        tags = [t.strip() for t in str(row["tags"]).split("|") if t.strip()]
        if not tags:
            tags = ["Uncategorized"]
        for t in tags:
            tag_rows.append({"job_id": row["job_id"], "tag": t})
    tags_df = pd.DataFrame(tag_rows)
    tags_df.to_csv(TAGS_PATH, index=False)

    print(f"Cleaned {len(df)} jobs (removed {removed} duplicates).")
    print(f"Wrote {CLEAN_PATH} and {TAGS_PATH}")


if __name__ == "__main__":
    main()
