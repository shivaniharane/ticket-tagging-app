import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "tickets.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            customer_email TEXT,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            confidence INTEGER NOT NULL,
            priority TEXT NOT NULL,
            assigned_team TEXT NOT NULL,
            reasoning TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alternatives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            confidence INTEGER NOT NULL,
            FOREIGN KEY (ticket_id) REFERENCES tickets (id)
        )
    """)
    conn.commit()
    conn.close()


def save_ticket(ticket_data: dict, result_data: dict, alternatives: list) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tickets (
            customer_name, customer_email, subject, description,
            category, confidence, priority, assigned_team, reasoning
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ticket_data.get("customer_name", ""),
        ticket_data.get("customer_email", ""),
        ticket_data["subject"],
        ticket_data["description"],
        result_data["category"],
        result_data["confidence"],
        result_data["priority"],
        result_data["assigned_team"],
        result_data["reasoning"]
    ))

    ticket_id = cursor.lastrowid

    for alt in alternatives:
        cursor.execute("""
            INSERT INTO alternatives (ticket_id, category, confidence)
            VALUES (?, ?, ?)
        """, (ticket_id, alt["category"], alt["confidence"]))

    conn.commit()
    conn.close()
    return ticket_id


def get_all_tickets() -> list:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM tickets ORDER BY created_at DESC
    """)
    tickets = [dict(row) for row in cursor.fetchall()]

    for ticket in tickets:
        cursor.execute("""
            SELECT category, confidence FROM alternatives
            WHERE ticket_id = ?
        """, (ticket["id"],))
        ticket["alternatives"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return tickets


def get_stats() -> dict:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM tickets")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as high FROM tickets WHERE priority = 'High'")
    high_priority = cursor.fetchone()["high"]

    cursor.execute("SELECT AVG(confidence) as avg_conf FROM tickets")
    avg_row = cursor.fetchone()["avg_conf"]
    avg_confidence = round(avg_row) if avg_row else 0

    cursor.execute("""
        SELECT category, COUNT(*) as count
        FROM tickets
        GROUP BY category
    """)
    category_counts = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return {
        "total": total,
        "high_priority": high_priority,
        "avg_confidence": avg_confidence,
        "category_counts": category_counts
    }