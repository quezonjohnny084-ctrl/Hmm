import sqlite3
import time

conn = sqlite3.connect("data.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    ref_by INTEGER,
    referrals INTEGER DEFAULT 0,
    key TEXT,
    key_expiry INTEGER
)
""")

conn.commit()


def add_user(user_id, ref_by=None):
    cursor.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    if cursor.fetchone():
        return

    cursor.execute("""
    INSERT INTO users (user_id, ref_by, referrals)
    VALUES (?, ?, 0)
    """, (user_id, ref_by))
    conn.commit()

    # ✅ STEP 2 REFERRAL SYSTEM
    if ref_by:
        cursor.execute("""
        UPDATE users
        SET referrals = referrals + 1
        WHERE user_id=?
        """, (ref_by,))
        conn.commit()

def get_user(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    return cursor.fetchone()


def save_key(user_id, key, expiry):
    cursor.execute("""
    UPDATE users
    SET key=?, key_expiry=?
    WHERE user_id=?
    """, (key, expiry, user_id))
    conn.commit()
    
    
   def set_key_if_not_exists(user_id, key, expiry):
    cursor.execute("SELECT key FROM users WHERE user_id=?", (user_id,))
    row = cursor.fetchone()

    if row and row[0]:
        return False

    cursor.execute("""
    UPDATE users
    SET key=?, key_expiry=?
    WHERE user_id=?
    """, (key, expiry, user_id))

    conn.commit()
    return True
    
    import time

def verify_key(user_id, key):
    cursor.execute("""
    SELECT key, key_expiry FROM users WHERE user_id=?
    """, (user_id,))
    
    row = cursor.fetchone()

    if not row:
        return "NO_USER"

    saved_key, expiry = row

    if not saved_key:
        return "NO_KEY"

    if saved_key != key:
        return "INVALID_KEY"

    if int(time.time()) > expiry:
        return "EXPIRED"

    return "VALID"
    
    import time

def get_user_key_info(user_id):
    cursor.execute("""
    SELECT user_id, key, key_expiry, referrals
    FROM users
    WHERE user_id=?
    """, (user_id,))
    
    return cursor.fetchone()
    
    cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    ref_by INTEGER,
    referrals INTEGER DEFAULT 0,
    key TEXT,
    key_expiry INTEGER,
    banned INTEGER DEFAULT 0
)
""")