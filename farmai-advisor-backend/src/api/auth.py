from typing import Optional, Dict, Any  # ADDED: Any
from datetime import datetime, timedelta
import os
import random
import string

# FastAPI imports - CORRECTED
from fastapi import Depends, HTTPException, status, Header, APIRouter  # ADDED: APIRouter
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, OAuth2PasswordBearer  # ADDED: OAuth2PasswordBearer

# Third-party imports
from jose import JWTError, jwt
from passlib.context import CryptContext

# Local imports
from src.api.models import UserLogin, TokenResponse, OTPRequest, OTPVerification
from src.api.database import get_database

# Security configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OTP storage (in production, use Redis)
otp_storage = {}  # phone_number: {"otp": "123456", "expires": datetime}

class AuthenticationSystem:
 
    
    def __init__(self):
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        print(f"🔐 Authentication System - Mode: {'Mock' if self.use_mock_data else 'Production'}")

    async def send_otp(self, phone_number: str) -> Dict[str, Any]:
    
        
        # Generate 6-digit OTP
        otp = ''.join(random.choices(string.digits, k=6))
        expires_at = datetime.now() + timedelta(minutes=10)  # 10 minute expiry
        
        # Store OTP
        otp_storage[phone_number] = {
            "otp": otp,
            "expires": expires_at,
            "attempts": 0
        }
        
        if self.use_mock_data:
            print(f"🎭 MOCK OTP for {phone_number}: {otp}")
            return {
                "success": True,
                "message": f"Mock OTP sent to {phone_number}",
                "otp_for_testing": otp,  # Only in mock mode!
                "expires_in_minutes": 10
            }
        else:
            # Send via SMS service
            try:
                # Use SMS tool to send OTP
                message = f"Your FarmAI login OTP is: {otp}. Valid for 10 minutes. Do not share this OTP with anyone."
                
                # This would integrate with SMS tool
                # await sms_tool.send(phone_number, message)
                
                return {
                    "success": True,
                    "message": "OTP sent successfully",
                    "expires_in_minutes": 10
                }
            except Exception as e:
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to send OTP: {str(e)}"
                )
    
    async def verify_otp(self, phone_number: str, otp: str) -> Dict[str, Any]:
        
        
        if phone_number not in otp_storage:
            raise HTTPException(
                status_code=400,
                detail="OTP not found or expired. Please request a new OTP."
            )
        
        stored_otp = otp_storage[phone_number]
        
        # Check expiry
        if datetime.now() > stored_otp["expires"]:
            del otp_storage[phone_number]
            raise HTTPException(
                status_code=400,
                detail="OTP expired. Please request a new OTP."
            )
        
        # Check attempts
        if stored_otp["attempts"] >= 3:
            del otp_storage[phone_number]
            raise HTTPException(
                status_code=400,
                detail="Too many failed attempts. Please request a new OTP."
            )
        
        # Verify OTP
        if stored_otp["otp"] != otp:
            stored_otp["attempts"] += 1
            raise HTTPException(
                status_code=400,
                detail=f"Invalid OTP. {3 - stored_otp['attempts']} attempts remaining."
            )
        
        # OTP verified - remove from storage
        del otp_storage[phone_number]
        
        return {
            "success": True,
            "phone_number": phone_number,
            "verified_at": datetime.now().isoformat()
        }
    
    def create_access_token(self, data: Dict) -> str:
        
        
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
    
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        
        
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            farmer_id: str = payload.get("sub")
            
            if farmer_id is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid authentication credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            return {
                "farmer_id": farmer_id,
                "is_admin": payload.get("is_admin", False),
                "expires": payload.get("exp"),
                "issued_at": payload.get("iat")
            }
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

# Global auth system instance
auth_system = AuthenticationSystem()

# Authentication router
auth_router = APIRouter()

@auth_router.post("/otp/request")
async def request_otp(otp_request: OTPRequest):
 
    
    try:
        result = await auth_system.send_otp(otp_request.phone_number)
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send OTP: {str(e)}"
        )

@auth_router.post("/otp/verify", response_model=TokenResponse)
async def verify_otp_and_login(
    otp_verification: OTPVerification,
    db = Depends(get_database)
):
    
    try:
        # Verify OTP
        verification_result = await auth_system.verify_otp(
            otp_verification.phone_number, 
            otp_verification.otp
        )
        
        # Check if farmer exists
        farmer_profile = await db.get_farmer_profile(otp_verification.phone_number)
        if not farmer_profile:
            raise HTTPException(
                status_code=404,
                detail="Farmer not registered. Please register first."
            )
        
        # Create access token
        token_data = {
            "sub": otp_verification.phone_number,
            "farmer_name": farmer_profile["name"],
            "is_admin": False,
            "iat": datetime.utcnow()
        }
        
        access_token = auth_system.create_access_token(token_data)
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # In seconds
            farmer_id=otp_verification.phone_number
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Login failed: {str(e)}"
        )

@auth_router.post("/admin/login", response_model=TokenResponse)
async def admin_login(login_data: UserLogin):
    """🔐 Admin login (password-based)"""
    
    # Simple admin authentication for demo
    admin_credentials = {
        "admin": "admin123",  # Change in production!
        "superuser": "super456"
    }
    
    if login_data.phone_number not in admin_credentials:
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials"
        )
    
    if not login_data.password or admin_credentials[login_data.phone_number] != login_data.password:
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials"
        )
    
    # Create admin token
    token_data = {
        "sub": login_data.phone_number,
        "is_admin": True,
        "admin_level": "super" if login_data.phone_number == "superuser" else "standard",
        "iat": datetime.utcnow()
    }
    
    access_token = auth_system.create_access_token(token_data)
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        farmer_id=login_data.phone_number
    )

# Dependency functions
async def get_current_farmer(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:

    
    return auth_system.verify_token(credentials.credentials)

async def verify_admin(current_user = Depends(get_current_farmer)) -> Dict[str, Any]:
    """Verify admin access"""
    
    if not current_user.get("is_admin", False):
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    
    return current_user
