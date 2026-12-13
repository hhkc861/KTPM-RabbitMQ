import argparse
import json
import uuid
from pathlib import Path

import pika
from common import connect


parser = argparse.ArgumentParser()

parser.add_argument(
    "--shared",
    action="store_true"
)

commands = parser.add_subparsers(
    dest="command",
    required=True
)

send = commands.add_parser("send")
send.add_argument("student_id")
send.add_argument("course_id")
send.add_argument("credits", type=int)

resend = commands.add_parser("resend")
resend.add_argument("event_id")

args = parser.parse_args()

log_file = Path(__file__).with_name("events.json")

events = (
    json.loads(log_file.read_text(encoding="utf-8"))
    if log_file.exists()
    else {}
)

if args.command == "send":
    if args.credits <= 0:
        parser.error("So tin chi phai lon hon 0")

    event = {
        "event_id": str(uuid.uuid4()),
        "student_id": args.student_id,
        "course_id": args.course_id,
        "credits": args.credits
    }

    events[event["event_id"]] = event

    log_file.write_text(
        json.dumps(events, indent=2),
        encoding="utf-8"
    )

else:
    if args.event_id not in events:
        parser.error("Khong tim thay event_id")

    event = events[args.event_id]

connection, channel, exchange = connect(args.shared)

try:
    channel.confirm_delivery()

    channel.basic_publish(
        exchange=exchange,
        routing_key="",
        body=json.dumps(event).encode("utf-8"),
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json",
            message_id=event["event_id"]
        ),
        mandatory=True
    )

    print("[PUBLISHER] Da gui thong bao:")
    print(json.dumps(event, indent=2))

finally:
    connection.close()