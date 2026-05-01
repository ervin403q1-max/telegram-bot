import sqlite3

conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

def create_tables():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        plan TEXT,
        duration TEXT,
        price INTEGER,
        status TEXT,
        config TEXT
    )
    """)

    conn.commit()

def add_user(user_id):
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()

def create_order(user_id, plan, duration, price):
    cursor.execute("""
    INSERT INTO orders (user_id, plan, duration, price, status)
    VALUES (?, ?, ?, ?, 'waiting')
    """, (user_id, plan, duration, price))
    conn.commit()

def get_waiting_orders():
    cursor.execute("SELECT * FROM orders WHERE status='waiting'")
    return cursor.fetchall()

def approve_order(order_id, config):
    cursor.execute("""
    UPDATE orders
    SET status='approved', config=?
    WHERE id=?
    """, (config, order_id))
    conn.commit()