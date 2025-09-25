from fastapi import FastAPI
from dotenv import load_dotenv
import pika
import logging
import os

import auth_routes
import ocr_routes

app = FastAPI()


load_dotenv()
logging.basicConfig(level=logging.INFO)

JWT_SECRET = os.getenv("JWT_SECRET")
AUTH_BASE_URL = os.getenv("AUTH_BASE_URL")
RABBITMQ_URL = os.getenv("RABBITMQ_URL")

print(f"RABBITMQ URL:=> {RABBITMQ_URL}")

connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
channel = connection.channel()
channel.queue_declare(queue="gatewayservice")
channel.queue_declare(queue="ocr_service")

# Add the router to the main app
app.include_router(auth_routes.router)
app.include_router(ocr_routes.router)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5001, reload=True)
    
    


