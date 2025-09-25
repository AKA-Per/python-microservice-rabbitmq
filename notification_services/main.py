import pika
import os
import sys
from dotenv import load_dotenv
import email_service

load_dotenv()
RABBITMQ_URL = os.environ.get('RABBITMQ_URL')

def main():
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()
    channel.queue_declare(queue='email_notification', durable=True)
    
    def callback(ch, method, properties, body):
        try:
            err = email_service.notification(body)
            if err:
                ch.basic_ack(delivery_tag=method.delivery_tag)
            else:
                ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            print(f"Error in process callback: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag)
            
    channel.basic_consume(queue='email_notification', on_message_callback=callback)
    
    
    print('[X] Notification Service waiting for messages. Press CTRL + C to exit.')
    
    channel.start_consuming()
    
    

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Notification service interrupted')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
    
