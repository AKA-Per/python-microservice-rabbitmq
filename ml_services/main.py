import pika
import json
from dotenv import load_dotenv
import os

load_dotenv()

from utils import OCRService
from utils import send_email_notification


connection = pika.BlockingConnection(pika.URLParameters(os.environ.get('RABBITMQ_URL')))
channel = connection.channel()
channel.queue_declare(queue='oct_service')

def on_request(ch, method, props, body):
    ocr_service = OCRService()
    response = ocr_service.process_request(body)
    send_email_notification(response['user_email'], response['ocr_text'], channel)
    ch.basic_publish(exchange='', routing_key=props.reply_to, properties=pika.BasicProperties(correlation_id=props.correlation_id), body=json.dumps(response))
    ch.basic_ack(delivery_tag=method.delivery_tag)



channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue='ocr_service', on_message_callback=on_request)

print("[X] Awaiting RPC request")
channel.start_consuming()
