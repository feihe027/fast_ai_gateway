from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from app.config import settings

# Secret key for JWT. In production, this should be in .env
SECRET_KEY = "your-secret-key-change-it-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# Use pbkdf2_sha256 which is pure python and doesn't have the 72 byte limit or binary dependency issues on Windows
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def get_password_hash(password):
    # Simply use the password as is. "123456" is definitely shorter than 72 bytes.
    # The error might be a red herring or due to some environment specific issue with passlib/bcrypt on Windows.
    # Let's try to just hash it directly first.
    return pwd_context.hash(password)

# Monkey patch bcrypt to fix version issue
import bcrypt
if not hasattr(bcrypt, '__about__'):
    class About:
        __version__ = bcrypt.__version__
    bcrypt.__about__ = About()

def verify_password(plain_password, hashed_password):
    if isinstance(plain_password, str):
        plain_password_bytes = plain_password.encode('utf-8')
    else:
        plain_password_bytes = plain_password
        
    if len(plain_password_bytes) > 72:
        plain_password_bytes = plain_password_bytes[:72]
        
    return pwd_context.verify(plain_password_bytes, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
