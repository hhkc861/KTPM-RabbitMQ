import sqlite3
import sys

from pathlib import Path
from common import consume


PRICE = 500_000

deduplicate = True
shared = "--shared" in sys.argv

db_name = "tuition"

if shared:
    db_name += "_shared"

if not deduplicate:
    db_name += "_before"

db_path = Path(__file__).with_name(db_name + ".db")

db = sqlite3.connect(db_path)

with db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            event_id TEXT,
            student_id TEXT,
            amount INTEGER
        )
    """)

    if deduplicate:
        db.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS unique_event
            ON payments(event_id)
        """)


def handle(event):
    student = event["student_id"]
    event_id = event["event_id"]
    amount = event["credits"] * PRICE

    with db:
        result = db.execute("""
            INSERT OR IGNORE INTO payments
            (event_id, student_id, amount)
            VALUES (?, ?, ?)
        """, (event_id, student, amount))

        total = db.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE student_id = ?
        """, (student,)).fetchone()[0]

        duplicate = result.rowcount == 0

    if duplicate:
        print("[TUITION] Thong bao trung - BO QUA")
    else:
        print(f"[TUITION] Cong: {amount:,} VND")

    print(f"Sinh vien: {student}")
    print(f"Mon hoc: {event['course_id']}")
    print(f"Event ID: {event_id}")
    print(f"Tong hoc phi: {total:,} VND")
    print("-" * 40)


if __name__ == "__main__":
    try:
        consume("tuition_queue", handle)
    finally:
        db.close()