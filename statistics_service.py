from collections import defaultdict
from common import consume


statistics = defaultdict(set)


def handle(event):
    course = event["course_id"]
    student = event["student_id"]

    statistics[course].add(student)

    print(f"[STATISTICS] Mon: {course}")
    print(f"Si so: {len(statistics[course])}")
    print(f"Event ID: {event['event_id']}")


if __name__ == "__main__":
    consume("statistics_queue", handle)