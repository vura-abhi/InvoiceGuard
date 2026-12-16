import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_NAME = Path(__file__).parent / "invoices.db"


def normalize(value):
    return "".join(
        char for char in str(value or "").casefold()
        if char.isalnum()
    )


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                vendor_key TEXT NOT NULL,
                invoice_key TEXT NOT NULL,
                total TEXT,
                currency TEXT,
                invoice_data TEXT,
                approved_at TEXT,
                UNIQUE(vendor_key, invoice_key)
            )
        """)


def check_duplicate(invoice):
    init_db()

    vendor_key = normalize(invoice.get("vendor_name"))
    invoice_key = normalize(invoice.get("invoice_number"))

    if not vendor_key or not invoice_key:
        return None

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        result = conn.execute("""
            SELECT * FROM invoices
            WHERE vendor_key = ?
            AND invoice_key = ?
        """, (vendor_key, invoice_key)).fetchone()

        return dict(result) if result else None


def save_invoice(invoice):
    init_db()

    vendor_key = normalize(invoice.get("vendor_name"))
    invoice_key = normalize(invoice.get("invoice_number"))

    if not vendor_key or not invoice_key:
        return False

    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("""
                INSERT INTO invoices (
                    vendor_name,
                    invoice_number,
                    vendor_key,
                    invoice_key,
                    total,
                    currency,
                    invoice_data,
                    approved_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                invoice.get("vendor_name"),
                invoice.get("invoice_number"),
                vendor_key,
                invoice_key,
                str(invoice.get("total")),
                invoice.get("currency"),
                json.dumps(invoice),
                datetime.now().isoformat(
                    timespec="seconds"
                )
            ))

        return True

    except sqlite3.IntegrityError:
        return False


def get_invoice_history():
    init_db()

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row

        results = conn.execute("""
            SELECT
                vendor_name,
                invoice_number,
                total,
                currency,
                approved_at
            FROM invoices
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in results]