from fastapi import APIRouter, HTTPException, UploadFile, File
import fastapi as _fastapi
from models.models import UserCredentials, UserRegistration, GenerateOtp, VerifyOtp
import requests
import os
import rpc_client
import base64

from jwt_validation import jwt_validation


router = APIRouter(prefix="", tags=["Machine Learning Service"])

@router.post("/ocr")
async def ocr(file: UploadFile = File(...), payload: dict = _fastapi.Depends(jwt_validation)):
    with open(file.filename, "wb") as buffer:
        buffer.write(file.file.read())
        
    
    ocr_rpc = rpc_client.OcrRcpClient()
    
    with open(file.filename, "rb") as buffer:
        file_data = buffer.read()
        file_base64 = base64.b64encode(file_data).decode()
        
    request_json = {
        'user_name': payload['name'],
        'user_email': payload['email'],
        'user_id': payload['id'],
        'file': file_base64
    }
    
    response = ocr_rpc.call(request_json)
    
    os.remove(file.filename)
    return response


