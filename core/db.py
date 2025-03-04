import sqlite3
from core.setings import db_filename

conn = sqlite3.connect(db_filename)
cursor = conn.cursor()