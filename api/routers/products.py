from fastapi import APIRouter, HTTPException, Depends, Query
from api.schemas import ProductCreate, ProductUpdate
from api.database import create_connection, close_connection
from api.dependencies import get_current_user, require_admin
from typing import Literal

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.post("",status_code=201)
def create_product(product : ProductCreate, admin : dict = Depends(require_admin)):
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""INSERT INTO products (name, description, price, quantity, category)
        VALUES (%s,%s,%s,%s,%s)""",
        (product.name, product.description, product.price, product.quantity, product.category))
        conn.commit()
        product_id = cursor.lastrowid
        return{
            "message" : "Product created successfully",
            "product_id" : product_id,
            "product" : product
        }
    finally:
        cursor.close()
        close_connection(conn)    

@router.get("")
def get_all_products(
    current_user: dict = Depends(get_current_user),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None),
    category: Literal[
        "Stationery", "Accessories", "Sports & Fitness",
        "Electronics", "Toys & Games", "Books", "Clothing",
        "Home & Kitchen", "Groceries", "Beauty & Personal Care"
    ] | None = Query(default=None),
    sort_by: Literal["id", "name", "price", "quantity"] = Query(default="id"),
    sort_order: Literal["asc", "desc"] = Query(default="asc")
    ):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    offset = (page - 1) * limit
    keyword = f"%{search}%"
    order_clause = f"ORDER BY {sort_by} {sort_order}"
    if sort_by != "id":
        order_clause += ", id ASC"
    try:
        if search and category:
            cursor.execute(f"""
                SELECT * FROM products
                WHERE (name LIKE %s OR description LIKE %s)
                AND category = %s
                {order_clause}
                LIMIT %s
                OFFSET %s
            """, (keyword, keyword, category, limit, offset))
        elif search:
            cursor.execute(f"""
                SELECT * FROM products
                WHERE name LIKE %s OR description LIKE %s
                {order_clause}
                LIMIT %s
                OFFSET %s
            """, (keyword, keyword, limit, offset))
        elif category:
            cursor.execute(f"""
                SELECT * FROM products
                WHERE category = %s
                {order_clause}
                LIMIT %s
                OFFSET %s
            """, (category, limit, offset))
        else:
            cursor.execute(f"""
                SELECT * FROM products
                {order_clause}
                LIMIT %s
                OFFSET %s
            """, (limit, offset))
        all_products = cursor.fetchall()
        if search and category:
            cursor.execute("""
                SELECT COUNT(*) AS total FROM products
                WHERE (name LIKE %s OR description LIKE %s)
                AND category = %s
            """, (keyword, keyword, category))
        elif search:
            cursor.execute("""
                SELECT COUNT(*) AS total FROM products
                WHERE name LIKE %s OR description LIKE %s
            """, (keyword, keyword))
        elif category:
            cursor.execute("""
                SELECT COUNT(*) AS total FROM products
                WHERE category = %s
            """, (category,))
        else:
            cursor.execute("""
                SELECT COUNT(*) AS total FROM products
            """)
        total_records = cursor.fetchone()["total"]
        total_pages = (total_records + limit - 1) // limit
        return {
            "total_records": total_records,
            "total_pages": total_pages,
            "current_page": page,
            "limit": limit,
            "products": all_products
        }
    finally:
        cursor.close()
        close_connection(conn)   

@router.get("/{product_id}")
def get_product(product_id : int, current_user : dict = Depends(get_current_user)):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
        product = cursor.fetchone()
        if not product:
            raise HTTPException(
                status_code = 404,
                detail = "Product not found"
            )
        return product    
    finally:
        cursor.close()
        close_connection(conn)   

@router.put("/{product_id}")
def update_product(product_id : int, product : ProductUpdate, admin : dict = Depends(require_admin)):
    conn = create_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id FROM products WHERE id = %s", (product_id,))
        exisitng_product = cursor.fetchone()
        if not exisitng_product:
            raise HTTPException(
                status_code = 404,
                detail = "Product not found"
            )

        cursor.execute("""UPDATE products SET name = %s, description = %s, price = %s, quantity = %s, category = %s
        WHERE id = %s""", (product.name, product.description, product.price, product.quantity, product.category, product_id))

        conn.commit()
        return {
            "message" : "Product updated successfully",
            "updated_product" : product,
            "product_id" : product_id
        }

    finally:
        cursor.close()
        close_connection(conn)  

@router.delete("/{product_id}")
def delete_product(product_id : int, admin : dict = Depends(require_admin)):
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id from products WHERE id = %s",(product_id,))
        existing_product = cursor.fetchone()
        if not existing_product:
            raise HTTPException(
                status_code = 404,
                detail = "Product not found"
            )
        cursor.execute("DELETE FROM products WHERE id = %s",(product_id,))
        conn.commit()
        return {
            "message": "Product deleted successfully",
            "product_id": product_id
        }
    finally:
        cursor.close()
        close_connection(conn)    