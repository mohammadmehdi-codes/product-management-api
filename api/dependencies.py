from api.security import verify_access_token
from api.database import create_connection
from fastapi import HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt


bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials : HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if credentials is None:
        raise HTTPException(
            status_code = 401,
            detail = "Access denied, token required",
            headers = {"WWW-Authenticate": "Bearer"}
        )
    token = credentials.credentials
    try:
        payload = verify_access_token(token)
        user_id = int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code = 401,
            detail = "Access denied, token has expired",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code = 401,
            detail = "Access denied, invalid token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except ValueError:
        raise HTTPException(
            status_code = 401,
            detail = "Invalid user or ID",
            headers={"WWW-Authenticate": "Bearer"}
        )
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""SELECT id, name, email, role FROM users WHERE id = %s""",(user_id,))
        existing_user = cursor.fetchone()
        if not existing_user:
            raise HTTPException(
                status_code = 401,
                detail = "User not found",
                headers={"WWW-Authenticate": "Bearer"}
            )
        return existing_user
    finally:
        cursor.close()
        conn.close()

def require_admin(current_user : dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code = 403,
            detail = "Access denied, admin access required"
        )
    return current_user    