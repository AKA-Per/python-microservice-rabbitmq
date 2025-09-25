import pika

url = 'amqp://guest:guest@127.0.0.1:5672/'
params = pika.URLParameters(url)

try:
    connection = pika.BlockingConnection(params)
    print("✅ Connected to RabbitMQ!")
except Exception as e:
    print("❌ Connection failed:", e)
