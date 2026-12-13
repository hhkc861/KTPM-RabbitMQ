from collections import defaultdict
from common import consume


schedules = defaultdict(set)


def handle(event):
    student = event["student_id"]
    course = event["course_id"]

    schedules[student].add(course)

    print(f"[SCHEDULE] Sinh vien: {student}")

    print(
        "Danh sach mon:",
        ", ".join(sorted(schedules[student]))
    )

    print(f"Event ID: {event['event_id']}")


if __name__ == "__main__":
    consume("schedule_queue", handle)