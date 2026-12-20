from fastapi import APIRouter, Depends
from api.schemas import UserUpdate
from api.database import create_connection, close_connection
from api.dependencies import get_current_user, require_admin

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/profile")
def get_profile(current_user : dict = Depends(get_current_user)):
    return current_user

@router.put("/profile")
def update_profile(user : UserUpdate, current_user : dict = Depends(get_current_user)):
    user_id = current_user["id"]
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET name = %s WHERE id = %s",(user.name, user_id))
        conn.commit()
        return{
            "message" : "Profile updated successfully",
            "user_id" : user_id,
            "new_name" : user.name
        }
    finally:
        cursor.close()
        close_connection(conn)

@router.get("/admin/users")
def get_all_users(admin : dict = Depends(require_admin)):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, email, role FROM users")
        users = cursor.fetchall()
        return users
    finally:
        cursor.close()
        conn.close()     


