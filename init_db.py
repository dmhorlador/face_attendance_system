"""
init_db.py – Run this once to initialise the database.
Usage: python init_db.py
"""
from models.db import init_db

if __name__ == '__main__':
    init_db()
    print('Database ready. Run: python app.py')
