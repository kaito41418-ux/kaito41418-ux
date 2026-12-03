"""Count changes and transfer months in a HM Land Registry monthly update CSV."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path

def summarize(path, month):
    first_day = date.fromisoformat(month + "-01")
    by_status = Counter()
    additions_by_month = Counter()
    with path.open("r", encoding="utf-8-sig", newline="") as raw:
        for line, fields in enumerate(csv.reader(raw), start=1):
            if len(fields) != 16 or fields[15] not in {"A", "C", "D"}:
                raise ValueError(f"Expected a 16-column change row with status A/C/D on line {line}.")
            status = fields[15]
            transfer_date = date.fromisoformat(fields[2].split()[0])
            by_status[status] += 1
            if status == "A":
                additions_by_month[transfer_date.strftime("%Y-%m")] += 1
    added = by_status["A"]
    same = additions_by_month[month]
    before_year = sum(n for key, n in additions_by_month.items() if key[:4] < str(first_day.year))
    with path.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
    return {
        "release_month": month, "csv_sha256": digest, "total_change_rows": by_status.total(),
        "added": added, "changed": by_status["C"], "deleted": by_status["D"],
        "added_with_transfer_in_release_month": same,
        "percent_of_additions_in_release_month": round(100 * same / added, 2) if added else None,
        "added_with_transfer_before_release_year": before_year,
        "additions_by_transfer_month": dict(sorted(additions_by_month.items()))
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("release_month", help="YYYY-MM as identified by the release page")
    args = parser.parse_args()
    print(json.dumps(summarize(args.csv, args.release_month), indent=2))
