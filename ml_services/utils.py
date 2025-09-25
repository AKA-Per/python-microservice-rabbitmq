import json
import base64
import pandas as pd
import keras_ocr
import pika
import pika.spec


class OCRService:
    
    def __init__(self):
        self.keras_pipeline = keras_ocr.pipeline.Pipeline()
        
    def keras_ocr(self, image_path):
        results = self.keras_pipeline.recognize([image_path])
        df = pd.DataFrame(results[0], columns=['text', 'bbox'])
        words = df['text'].tolist()
        sentence = ' '.join(words)
        return sentence
    
    def process_request(self, message):
        message_body = json.loads(message)
        user_name = message_body['user_name']
        user_email = message_body['user_email']
        user_id = message_body['user_id']
        file_base64 = message_body['file']
        print(f"[X] User Id: {user_id} =>> Request received from gateway")
        print(f"[X] Processing request for {user_name}")
        
        file_data = base64.b64decode(file_base64.encode())
        with open('artifacts/decoded_file.png', 'wb') as f:
            f.write(file_data)
            
        image_path = 'artifacts/decoded_file.png'
        ocr_txt = self.keras_ocr(image_path=image_path)
        print("[X] OCR Processing Done")
        
        response = {
            "user_id": user_id,
            "user_name": user_name,
            "user_email": user_email,
            "ocr_text": ocr_txt
        }
        
        return response
    

def send_email_notification(email, ocr_text, channel):
    message = {
        'email': email,
        'subject': 'OCR Process Complete!!',
        'body': f"We are pleased to inform you that the OCR (Optical Character Recognition) process for your image has been successfully completed.\n The extracted text has been processed and is now ready for use. \n\n OCR Text: {ocr_text}",
        'other': 'null'
    }
    
    try:
        channel.basic_publish(
            exchange = "",
            routing_key='email_notification',
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=pika.spec.PERSISTENT_DELIVERY_MODE)
        )
        print('Sent OCR process complete email notification')
    except Exception as err:
        print(f"Failed to publish email notification: {err}")
        
    
        