from typing import List, Dict, Any, Optional
from database import get_connection


class BookstoreService:
    """Handles business logic, inventory operations, purchasing, and sales reports."""

    @staticmethod
    def add_book(title: str, author: str, price: float, stock: int) -> int:
        clean_title = title.strip()
        clean_author = author.strip()
        if not clean_title or not clean_author:
            raise ValueError("Title and Author cannot be empty.")
        if price < 0:
            raise ValueError("Price cannot be negative.")
        if stock < 0:
            raise ValueError("Stock quantity cannot be negative.")

        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO books (title, author, price, stock) VALUES (?, ?, ?, ?)",
                (clean_title, clean_author, float(price), int(stock)),
            )
            conn.commit()
            return int(cursor.lastrowid)

    @staticmethod
    def edit_book(book_id: int, title: str, author: str, price: float, stock: int) -> None:
        clean_title = title.strip()
        clean_author = author.strip()
        if not clean_title or not clean_author:
            raise ValueError("Title and Author cannot be empty.")
        if price < 0:
            raise ValueError("Price cannot be negative.")
        if stock < 0:
            raise ValueError("Stock quantity cannot be negative.")

        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE books
                SET title = ?, author = ?, price = ?, stock = ?
                WHERE id = ?
                """,
                (clean_title, clean_author, float(price), int(stock), int(book_id)),
            )
            if cursor.rowcount == 0:
                raise LookupError(f"Book with ID {book_id} not found.")
            conn.commit()

    @staticmethod
    def delete_book(book_id: int) -> None:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM sales WHERE book_id = ?", (int(book_id),))
            sales_count = cursor.fetchone()["cnt"]
            if sales_count > 0:
                raise ValueError(
                    "Cannot delete a book that has existing sales records. Set stock to 0 instead."
                )

            cursor.execute("DELETE FROM books WHERE id = ?", (int(book_id),))
            if cursor.rowcount == 0:
                raise LookupError(f"Book with ID {book_id} not found.")
            conn.commit()

    @staticmethod
    def get_books(search_query: str = "") -> List[Dict[str, Any]]:
        query = f"%{search_query.strip()}%"
        with get_connection() as conn:
            cursor = conn.cursor()
            if search_query.strip():
                cursor.execute(
                    """
                    SELECT id, title, author, price, stock
                    FROM books
                    WHERE title LIKE ? OR author LIKE ?
                    ORDER BY id ASC
                    """,
                    (query, query),
                )
            else:
                cursor.execute(
                    "SELECT id, title, author, price, stock FROM books ORDER BY id ASC"
                )
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_book_by_id(book_id: int) -> Optional[Dict[str, Any]]:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, author, price, stock FROM books WHERE id = ?",
                (int(book_id),),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def purchase_book(book_id: int, quantity: int) -> Dict[str, Any]:
        if quantity <= 0:
            raise ValueError("Purchase quantity must be greater than 0.")

        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, author, price, stock FROM books WHERE id = ?",
                (int(book_id),),
            )
            book = cursor.fetchone()
            if not book:
                raise LookupError(f"Book with ID {book_id} does not exist.")

            current_stock = int(book["stock"])
            if quantity > current_stock:
                raise ValueError(
                    f"Insufficient stock for '{book['title']}'. Available: {current_stock}, Requested: {quantity}."
                )

            new_stock = current_stock - int(quantity)
            total_price = round(float(book["price"]) * int(quantity), 2)

            cursor.execute(
                "UPDATE books SET stock = ? WHERE id = ?",
                (new_stock, int(book_id)),
            )
            cursor.execute(
                "INSERT INTO sales (book_id, quantity, total_price) VALUES (?, ?, ?)",
                (int(book_id), int(quantity), total_price),
            )
            conn.commit()

            return {
                "sale_id": cursor.lastrowid,
                "book_id": int(book["id"]),
                "title": book["title"],
                "quantity": int(quantity),
                "unit_price": float(book["price"]),
                "total_price": total_price,
                "remaining_stock": new_stock,
            }

    @staticmethod
    def generate_sales_report() -> Dict[str, Any]:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT
                    s.id AS sale_id,
                    s.book_id,
                    b.title,
                    b.author,
                    s.quantity,
                    s.total_price,
                    s.sale_date
                FROM sales s
                JOIN books b ON s.book_id = b.id
                ORDER BY s.sale_date DESC, s.id DESC
                """
            )
            rows = [dict(r) for r in cursor.fetchall()]

            total_transactions = len(rows)
            total_units_sold = sum(int(r["quantity"]) for r in rows)
            total_revenue = round(sum(float(r["total_price"]) for r in rows), 2)

            return {
                "transactions": rows,
                "total_transactions": total_transactions,
                "total_units_sold": total_units_sold,
                "total_revenue": total_revenue,
            }
