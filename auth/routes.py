from fastapi import APIRouter
import schemas as _schemas
import sqlalchemy.orm as _orm
import fastapi as _fastapi
import service as _services
import models as _models
import logging
import pika
import os
from dotenv import load_dotenv

load_dotenv()

# connection = pika.BlockingConnection(pika.URLParameters(os.environ.get("RABBITMQ_URL")))
# channel = connection.channel()
# channel.queue_declare(queue="email_notification")
channel = None

router = APIRouter(prefix="/api", tags=["User Auth"])

@router.post("/users")
async def create_user(
    user: _schemas.UserCreate,
    db: _orm.Session = _fastapi.Depends(_services.get_db)
):
    db_user = await _services.get_user_by_email(email=user.email, db=db)
    
    if db_user:
        logging.info("User with the email already exist.")
        raise _fastapi.HTTPException(status_code=200, detail="User with the email already exist.")
    user = await _services.create_user(user=user, db=db)
    
    return _fastapi.HTTPException(status_code=201, detail="User Registered, Please verify the email to activate the account!")


@router.post("/token")
async def generate_token(user_data: _schemas.GenerateUserToken, db: _orm.Session = _fastapi.Depends(_services.get_db)):
    user = await _services.authenticate_user(email=user_data.username, password=user_data.password, db=db)
    
    if user == 'is_verified_false':
        logging.info("Email verification is pending. Please verify your email to proceed.")
        raise _fastapi.HTTPException(status_code=403, detail='Email verification is pending. Please verify your email to proceed.')
    if not user:
        logging.info("Invalid credentials")
        raise _fastapi.HTTPException(status_code=401, detail='Invalid credentials.')
    logging.info('JWT Token Generated')
    return await _services.create_token(user=user)

@router.get("/users/me", response_model=_schemas.User)
async def get_user(user: _schemas.User = _fastapi.Depends(_services.get_current_user)):
    return user

@router.get("/users/profile")
async def get_user(email: str, db: _orm.Session = _fastapi.Depends(_services.get_db)):
    return db.query(_models.User and _models.Address).filter_by(email = email).first()

@router.post("/users/generate_otp")
async def send_otp_mail(user_data: _schemas.GenerateOtp, db: _orm.Session = _fastapi.Depends(_services.get_db)):
    user = await _services.get_user_by_email(email=user_data.email, db = db)
    if not user:
        raise _fastapi.HTTPException(status_code=404, detail='User not found.')
    if user.is_verfied:
        raise _fastapi.HTTPException(status_code=400, detail='User is already verified.')
    
    otp = _services.generate_otp()
    print(otp)
    _services.send_otp(email=user.email, otp=otp, channel=channel)
    
    user.otp = otp
    db.add(user)
    db.commit()
    
    return {'status': 200, 'message': 'Otp sent successfully.'}

@router.post("/users/verify_otp")
async def verify_otp(userdata: _schemas.VerifyOtp, db: _orm.Session = _fastapi.Depends(_services.get_db)):
    user = await _services.get_user_by_email(email=userdata.email, db=db)
    
    if not user:
        raise _fastapi.HTTPException(status_code=404, detail='User not found.')
    
    if not user.otp or user.otp != userdata.otp:
        raise _fastapi.HTTPException(status_code=400, detail='Invalid OTP')
    
    user.is_verfied = True
    db.add(user)
    db.commit()
    return {'status': 200, 'message': 'User is verified successfully.'}


    
    