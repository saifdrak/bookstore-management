import os
import sys
import sqlite3
from pathlib import Path


def get_app_data_dir() -> Path:
    """Return a writable directory next to the .exe (or script) for storing bookstore.db."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


DB_PATH = get_app_data_dir() / "bookstore.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Initialize SQLite database tables and seed sample data if empty."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                stock INTEGER NOT NULL CHECK(stock >= 0)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                total_price REAL NOT NULL CHECK(total_price >= 0),
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE RESTRICT
            )
        """)

        cursor.execute("SELECT COUNT(*) AS count FROM books")
        count = cursor.fetchone()["count"]
        if count == 0:
            sample_books = [
                ("Clean Code", "Robert C. Martin", 34.99, 12),
                ("The Pragmatic Programmer", "Andrew Hunt", 42.50, 8),
                ("Design Patterns", "Erich Gamma", 49.00, 5),
                ("Introduction to Algorithms", "Thomas H. Cormen", 65.00, 6),
                ("Refactoring", "Martin Fowler", 39.95, 10),
            ]
            cursor.executemany(
                "INSERT INTO books (title, author, price, stock) VALUES (?, ?, ?, ?)",
                sample_books,
            )
        conn.commit()
