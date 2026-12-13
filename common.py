import json
import sys
import pika


def connect(shared=False):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host="127.0.0.1")
    )

    channel = connection.channel()

    exchange = (
        "registration.shared"
        if shared
        else "registration.events"
    )

    channel.exchange_declare(
        exchange=exchange,
        exchange_type="fanout",
        durable=True
    )

    return connection, channel, exchange


def consume(queue_name, handler):
    shared = "--shared" in sys.argv

    connection, channel, exchange = connect(shared)

    if shared:
        queue_name = "shared_queue"

    channel.queue_declare(
        queue=queue_name,
        durable=True,
        exclusive=False,
        auto_delete=False
    )

    channel.queue_bind(
        exchange=exchange,
        queue=queue_name
    )

    channel.basic_qos(prefetch_count=1)

    def callback(ch, method, properties, body):
        event = json.loads(body.decode("utf-8"))

        handler(event)

        ch.basic_ack(
            delivery_tag=method.delivery_tag
        )

    channel.basic_consume(
        queue=queue_name,
        on_message_callback=callback,
        auto_ack=False
    )

    print(f"Dang lang nghe: {queue_name}")

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        pass
    finally:
        connection.close()