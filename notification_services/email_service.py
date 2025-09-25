import smtplib, os, json
from email.message import EmailMessage
from dotenv import load_dotenv
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

load_dotenv()

def notification(message):
    try:
        message = json.loads(message)
        print(message)
        receiver_address = message['email']
        subject = message['subject']
        body = message['body']
        other = message['other']
        
        sender_address = os.environ.get('MAIL_ADDRESS')
        sender_password = os.environ.get('MAIL_PASSWORD')
        
        smtp_server = os.environ.get('SMTP_SERVER')
        smtp_port = os.environ.get('SMTP_PORT')
        
        print(sender_address)
        print(sender_password)
        
        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = sender_address
        msg['To'] = receiver_address
        msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_address, sender_password)
            server.sendmail(sender_address, receiver_address, msg.as_string())
            server.quit()
            
        print('Mail Sent')
    except Exception as e:
        print(e)
        print(f"Error sending email: {e}")
    

