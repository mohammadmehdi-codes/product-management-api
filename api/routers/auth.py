from fastapi import APIRouter
from api.schemas import UserRegister, UserLogin
from api.security import hash_password, verify_password, create_access_token
from api.database import create_connection
from fastapi import HTTPException

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register", status_code=201)
def user_register(user : UserRegister):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
        existing_user = cursor.fetchone()
        if existing_user:
            raise HTTPException(
                status_code = 409,
                detail = "Email already exist"
            )
        hashed = hash_password(user.password)
        cursor.execute("""INSERT INTO users (name, email, password) Values (%s, %s, %s)""", 
                        (user.name, user.email, hashed))
        conn.commit()
        return {
            "message" : "User registered sucessfully"
        }
    finally:
        cursor.close()
        conn.close()

@router.post("/login")
def user_login(user : UserLogin):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""SELECT * FROM users WHERE email = %s""",
                        (user.email,))
        existing_user = cursor.fetchone()
        if not existing_user:
            raise HTTPException(
                status_code = 401,
                detail = "Invalid email or password"
            )
        if not verify_password(user.password, existing_user["password"]):
            raise HTTPException(
                status_code = 401,
                detail = "Invalid email or password"
            )
        token = create_access_token(existing_user["id"])
        return {
            "access_token" : token,
            "token_type" : "bearer"
        }
    finally:        
        cursor.close()
        conn.close()     