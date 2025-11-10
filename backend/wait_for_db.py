import time
import os
import pymysql

DB_HOST = os.environ.get("DB_HOST", "db")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASS = os.environ.get("DB_PASS", "rootpass")
DB_NAME = os.environ.get("DB_NAME", "complaintsdb")

while True:
    try:
        conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
        conn.close()
        print("Database available")
        break
    except pymysql.MySQLError:
        print("Waiting for db...")
        time.sleep(3)

