import sqlite3
import threading
from core.setings import db_filename

_thread_local = threading.local()

def get_connection(db_filename):
    if not hasattr(_thread_local, 'conn'):
        _thread_local.conn = sqlite3.connect(db_filename)
        _thread_local.conn.row_factory = sqlite3.Row  
    return _thread_local.conn

def get_cursor(db_filename):
    conn = get_connection(db_filename)
    cursor = conn.cursor() 
    return conn, cursor

def close_connection():
    conn = getattr(_thread_local, 'conn', None)
    cursor = getattr(_thread_local, 'cursor', None)

    if cursor:
        del _thread_local.cursor  

    if conn:
        conn.close()
        del _thread_local.conn 
        
# conn = sqlite3.connect(db_filename)
# cursor = conn.cursor()