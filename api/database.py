import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

host = os.getenv("DB_HOST")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
database = os.getenv("DB_NAME")

def create_connection():
    if host is None or user is None or password is None or database is None:
        raise RuntimeError("Database configuration is missing")
        
    conn = mysql.connector.connect(
        host = host,
        user = user,
        password = password,
        database = database
        )
    return conn

def close_connection(conn):
    if conn is not None:
        conn.close()
