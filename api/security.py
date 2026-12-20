from pwdlib import PasswordHash
import jwt
from datetime import datetime, timezone, timedelta
import os
from dotenv import load_dotenv

password_hash = PasswordHash.recommended()

def hash_password(password:str) -> str:
    return password_hash.hash(password)

def verify_password(password:str, hashed_password:str) -> bool:
    return password_hash.verify(password, hashed_password)

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

if not SECRET_KEY:
    raise RuntimeError ("JWT secret key is missing")


def create_access_token(user_id : int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub" : str(user_id),
        "exp" : expire
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_access_token(token : str) ->dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options = { "require" : ["sub", "exp"]})