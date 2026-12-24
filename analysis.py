"""Load synthetic insurance claims into SQLite and answer business questions."""
import csv
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "claims.csv"

SCHEMA = """
CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    claim_date TEXT NOT NULL,
    province TEXT NOT NULL,
    category TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Paid', 'Rejected', 'Pending')),
    claimed_rand INTEGER NOT NULL CHECK (claimed_rand > 0)
);
"""

QUERIES = {
    "Overview": """
        SELECT COUNT(*) AS claims,
               SUM(claimed_rand) AS total_claimed_R,
               SUM(CASE WHEN status = 'Paid' THEN claimed_rand ELSE 0 END) AS total_paid_R,
               COUNT(CASE WHEN status = 'Paid' THEN 1 END) AS paid_claims,
               COUNT(CASE WHEN status = 'Rejected' THEN 1 END) AS rejected_claims,
               COUNT(CASE WHEN status = 'Pending' THEN 1 END) AS pending_claims
        FROM claims
    """,
    "By category": """
        SELECT category, COUNT(*) AS claims,
               SUM(claimed_rand) AS total_claimed_R,
               SUM(CASE WHEN status = 'Paid' THEN claimed_rand ELSE 0 END) AS total_paid_R
        FROM claims GROUP BY category
        ORDER BY total_claimed_R DESC, category
    """,
    "By province": """
        SELECT province, COUNT(*) AS claims,
               ROUND(AVG(claimed_rand), 2) AS average_claim_R
        FROM claims GROUP BY province
        ORDER BY average_claim_R DESC, province
    """,
    "Monthly trend": """
        SELECT substr(claim_date, 1, 7) AS month,
               COUNT(*) AS claims, SUM(claimed_rand) AS total_claimed_R
        FROM claims GROUP BY month ORDER BY month
    """,
    "Approval rate (decided claims only)": """
        SELECT category,
               COUNT(CASE WHEN status <> 'Pending' THEN 1 END) AS decided,
               ROUND(100.0 * COUNT(CASE WHEN status = 'Paid' THEN 1 END)
                   / NULLIF(COUNT(CASE WHEN status <> 'Pending' THEN 1 END), 0), 1)
                   AS approval_percent
        FROM claims GROUP BY category ORDER BY category
    """,
}


def load_claims(conn, path=DATA):
    """Validate the CSV and insert rows in a single transaction."""
    rows = []
    with Path(path).open(newline="", encoding="utf-8") as file:
        for row_number, row in enumerate(csv.DictReader(file), start=2):
            try:
                claim_id = row["claim_id"].strip()
                claim_date = date.fromisoformat(row["claim_date"]).isoformat()
                province = row["province"].strip()
                category = row["category"].strip()
                status = row["status"].strip()
                amount = int(row["claimed_rand"])
                if not all((claim_id, province, category)) or amount <= 0:
                    raise ValueError("Required value missing or invalid amount")
                if status not in ("Paid", "Rejected", "Pending"):
                    raise ValueError("Unknown status")
                rows.append((claim_id, claim_date, province, category, status, amount))
            except (KeyError, TypeError, ValueError, AttributeError) as exc:
                raise ValueError(f"Invalid data at CSV line {row_number}: {exc}") from exc
    if not rows:
        raise ValueError("CSV contains no claims")
    with conn:
        conn.executemany("INSERT INTO claims VALUES (?, ?, ?, ?, ?, ?)", rows)


def markdown_table(cursor):
    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()
    output = ["| " + " | ".join(columns) + " |",
              "| " + " | ".join("---" for _ in columns) + " |"]
    for row in rows:
        output.append("| " + " | ".join("N/A" if value is None else str(value)
                                       for value in row) + " |")
    return "\n".join(output)


def write_report(conn, output_path):
    sections = [
        "# Insurance claims analysis",
        "Synthetic learning dataset. Amounts are in whole South African rand (ZAR).",
        "Paid claims are assumed to be paid in full; rejected and pending claims have no payment.",
    ]
    for heading, query in QUERIES.items():
        sections.extend([f"## {heading}", markdown_table(conn.execute(query))])
    sections.append("Approval rate excludes pending claims. Claim frequency here means record counts, not claims per insured policy.")
    Path(output_path).write_text("\n\n".join(sections) + "\n", encoding="utf-8")


def main():
    output = ROOT / "reports" / "summary.md"
    output.parent.mkdir(exist_ok=True)
    with sqlite3.connect(":memory:") as conn:
        conn.executescript(SCHEMA)
        load_claims(conn)
        write_report(conn, output)
    print(f"Report saved: {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
