import pymysql
from pymysql.cursors import DictCursor
from config import *
from flask import g
import time

conn = None
connCreation = 0.0
gcSeconds = 8 * 3600 # 8 hours

def dbConn():
    global conn, connCreation

    if "db" not in g:
        now = time.time()
        if conn is None or (now - connCreation) >= gcSeconds:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
                # gets a connection to the database using the config values
            conn = pymysql.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                cursorclass = DictCursor,
                autocommit=True
            )
            connCreation = now
        else:
            # reconnect the socket
            conn.ping(reconnect=True)
        g.db = conn
    return g.db