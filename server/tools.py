# server.tools.py
import sqlite3

from db.db import get_conn
from langchain_core.tools import tool

@tool
def find_books(q: str, by: str = "title") -> list:
    """Find books by title or author.
    
    Args:
        q: The search query string
        by: Search by 'title' or 'author' (default: 'title')
    
    Returns:
        List of books matching the search criteria
    """
    if by not in ("title", "author"):
        raise ValueError("by must be 'title' or 'author'")

    with get_conn() as conn:  # ← استخدم with
        conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
        cur = conn.cursor()


        cur.execute(
            f"SELECT isbn, title, author, price, stock FROM books WHERE {by} LIKE ?",
            (f"%{q}%",)
        )

        rows = cur.fetchall()
    return rows

@tool
def create_order(customer_id: int, items: list[dict]) -> dict:
    """
    Create a new order and reduce stock.

    Args:
        customer_id: The customer's ID
        items: List of items, each with 'isbn' (str) and 'quantity' (int)
               Example: [{"isbn": "9780132350884", "quantity": 2}]

    Returns:
        dict with success status, order_id, items, and total
    """
    with get_conn() as conn: 
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        try:
            # Validate stock for all items first
            for item in items:
                isbn = item['isbn']
                qty = item['quantity']

                cursor.execute("SELECT title, stock, price FROM books WHERE isbn = ?", (isbn,))
                row = cursor.fetchone()

                if not row:
                    return {"success": False, "error": f"Book with ISBN {isbn} not found"}

                if row['stock'] < qty:
                    return {
                        "success": False,
                        "error": f"Insufficient stock for '{row['title']}'. Available: {row['stock']}, Requested: {qty}"
                    }

            # Create order
            cursor.execute(
                "INSERT INTO orders (customer_id, status_order) VALUES (?, ?)",
                (customer_id, "pending")
            )
            order_id = cursor.lastrowid

            total_price = 0
            order_details = []

            for item in items:
                isbn = item['isbn']
                qty = item['quantity']

                # Fetch book details
                cursor.execute("SELECT title, stock, price FROM books WHERE isbn = ?", (isbn,))
                row = cursor.fetchone()

                old_stock = row['stock']
                price = row['price']
                title = row['title']

                # Insert order item WITHOUT price ← هنا التغيير
                cursor.execute(
                    "INSERT INTO order_items (order_id, isbn, quantity) VALUES (?, ?, ?)",
                    (order_id, isbn, qty)
                )

                # Update stock
                new_stock = old_stock - qty
                cursor.execute("UPDATE books SET stock = ? WHERE isbn = ?", (new_stock, isbn))

                total_price += price * qty
                order_details.append({
                    "title": title,
                    "isbn": isbn,
                    "quantity": qty,
                    "old_stock": old_stock,
                    "new_stock": new_stock
                })

            conn.commit()

            return {
                "success": True,
                "order_id": order_id,
                "customer_id": customer_id,
                "items": order_details,
                "total": round(total_price, 2)
            }

        except Exception as e:
            conn.rollback()
            return {"success": False, "error": f"Failed to create order: {str(e)}"}
       
@tool
def restock_book(isbn: str, quantity: int) -> dict:
    """Restock a book by ISBN and quantity."""

    with get_conn() as conn:  
        conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
        cur = conn.cursor()

        # Check if book exists
        cur.execute("SELECT * FROM books WHERE isbn = ?", (isbn,))
        if not cur.fetchone():
            return {"success": False, "error": f"Book with ISBN {isbn} not found"}
        
        # Get old stock
        cur.execute("SELECT stock FROM books WHERE isbn = ?", (isbn,))
        old_stock = cur.fetchone()['stock']
        
        # Update stock
        cur.execute("UPDATE books SET stock = stock + ? WHERE isbn = ?", (quantity, isbn))
        
        # Get result
        cur.execute("SELECT isbn, title, stock FROM books WHERE isbn = ?", (isbn,))
        result = cur.fetchone()
        
        conn.commit()
    
    return {
        "success": True,
        "isbn": result['isbn'],
        "title": result['title'],
        "old_stock": old_stock,
        "quantity_added": quantity,
        "new_stock": result['stock']
    }

@tool
def update_price(isbn: str, price: float) -> dict:
    """Update the price of a book by ISBN.
    
    Args:
        isbn: The ISBN of the book
        price: The new price for the book
    
    Returns:
        Dictionary with updated book information
    """
    with get_conn() as conn:
        conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
        cur = conn.cursor()

        cur.execute(
            "UPDATE books SET price = ? WHERE isbn = ?",
            (price, isbn)
        )

        cur.execute(
            "SELECT isbn, title, price FROM books WHERE isbn = ?",
            (isbn,)
        )

        result = cur.fetchone()
        conn.commit()
    return result

@tool
def order_status(order_id: int) -> list:
    """Check the status of an order by order ID.
    
    Args:
        order_id: The ID of the order to check
    
    Returns:
        List of order details including customer and items
    """
    with get_conn() as conn:
        conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
        cur = conn.cursor()

        print(f"#Checking status for order ID: {order_id}" )  # Debugging log 
        cur.execute("""
            SELECT o.id AS order_id, c.name AS customer, b.title, oi.quantity
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            JOIN order_items oi ON o.id = oi.order_id
            JOIN books b ON oi.isbn = b.isbn
            WHERE o.id = ?
        """, (order_id,))

        rows = cur.fetchall()
        print(f"#Order status result: {rows}")  # Debugging log
    return rows

@tool
def inventory_summary(threshold: int = 5) -> list:
    """Show all books with stock less than or equal to a threshold.
    
    Args:
        threshold: The stock threshold (default: 5)
    
    Returns:
        List of books with low stock
    """
    with get_conn() as conn:
        conn.row_factory = lambda cursor, row: {col[0]: row[idx] for idx, col in enumerate(cursor.description)}
        cur = conn.cursor()

        cur.execute(
            "SELECT isbn, title, stock FROM books WHERE stock <= ? ORDER BY stock ASC",
            (threshold,)
        )

        rows = cur.fetchall()
    return rows