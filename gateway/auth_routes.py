from fastapi import APIRouter, HTTPException
from models.models import UserCredentials, UserRegistration, GenerateOtp, VerifyOtp
import requests
import os


AUTH_BASE_URL = os.getenv("AUTH_BASE_URL")


router = APIRouter(prefix="/auth", tags=["Authentication Server"])

@router.post("/login")
async def login(user_data: UserCredentials):
    try:
        response = requests.post(f"{AUTH_BASE_URL}/api/token", json={"username": user_data.username, "password": user_data.password})
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.json())
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Authentication service is unavailable")
    

@router.post("/register")
async def register(user_data: UserRegistration):
    try:
        response = requests.post(f"{AUTH_BASE_URL}/api/users", json={"name": user_data.name, "email": user_data.email, "password": user_data.password})
        if response.status_code == 200:
            return response.json()
        else: 
            raise HTTPException(status_code=response.status_code, detail=response.json())
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Authentication service is unavailable")
    
    

@router.post("/generate_otp")
async def generate_otp(user_data: GenerateOtp):
    try:
        response = requests.post(f"{AUTH_BASE_URL}/api/users/generate_otp", json={"email": user_data.email})
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.json())
        
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Authentication service is unavailable")
    

@router.post("/verify_otp")
async def verify_otp(user_data: VerifyOtp):
    try:
        response = requests.post(f"{AUTH_BASE_URL}/api/users/verify_otp", json={"email": user_data.email, "otp": user_data.otp})
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.json())
        
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Authentication service is unavailable")
    


        