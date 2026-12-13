from common import consume


def handle(event):
    print(
        f"[EMAIL] Da gui email cho "
        f"{event['student_id']} - "
        f"Mon: {event['course_id']}"
    )

    print(f"Event ID: {event['event_id']}")


if __name__ == "__main__":
    consume("email_queue", handle)