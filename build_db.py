"""
build_db.py
-----------
Loads the cleaned CSVs into a SQLite database (job_market.db) so the
business questions can be answered in real SQL, not just pandas.
"""

import sqlite3
import pandas as pd

DB_PATH = "job_market.db"

def main():
    jobs = pd.read_csv("data/jobs_clean.csv")
    tags = pd.read_csv("data/jobs_tags.csv")

    conn = sqlite3.connect(DB_PATH)
    jobs.to_sql("jobs", conn, if_exists="replace", index=False)
    tags.to_sql("tags", conn, if_exists="replace", index=False)

    conn.execute("CREATE INDEX IF NOT EXISTS idx_tags_job_id ON tags(job_id);")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_tags_tag ON tags(tag);")
    conn.commit()

    print(f"Built {DB_PATH} with {len(jobs)} jobs and {len(tags)} tag rows.")
    conn.close()

if __name__ == "__main__":
    main()
