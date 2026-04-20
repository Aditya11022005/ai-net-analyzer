import logging
import os
import sqlite3
from datetime import datetime

# Setup logging
LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "scanner.log"),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def log_scan(user_input, duration, status="Success", error=None):
    logging.info(f"Scan Input: {user_input} | Duration: {duration}s | Status: {status} | Error: {error}")

# Database logic
DB_PATH = "scanner_history.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        ip_range TEXT,
        results_json TEXT
    )
    ''')
    conn.commit()
    conn.close()

def save_scan_result(ip_range, results_json):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO scans (ip_range, results_json) VALUES (?, ?)', (ip_range, results_json))
    conn.commit()
    conn.close()

def get_last_scan(ip_range):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT results_json FROM scans WHERE ip_range = ? ORDER BY timestamp DESC LIMIT 1', (ip_range,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

# Ensure DB is initialized
init_db()
