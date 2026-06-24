import os
import sqlite3
import sys
from datetime import date, datetime
from contextlib import contextmanager


def app_dir():
    """Return a writable app folder that also works when packed by PyInstaller."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class Database:
    def __init__(self, filename="rental_shop.db"):
        self.path = os.path.join(app_dir(), filename)
        self.init_db()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def connection(self):
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self):
        with self.connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tools (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    available_qty INTEGER NOT NULL DEFAULT 0,
                    rate_per_day REAL NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rentals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    tool_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    rent_date TEXT NOT NULL,
                    return_date TEXT NOT NULL,
                    actual_return_date TEXT,
                    days INTEGER,
                    amount REAL,
                    returned INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    def dashboard_stats(self):
        with self.connection() as conn:
            available = conn.execute(
                "SELECT COALESCE(SUM(available_qty), 0) FROM tools"
            ).fetchone()[0]
            rented_qty = conn.execute(
                "SELECT COALESCE(SUM(quantity), 0) FROM rentals WHERE returned = 0"
            ).fetchone()[0]
            active = conn.execute(
                "SELECT COUNT(*) FROM rentals WHERE returned = 0"
            ).fetchone()[0]
            return {
                "total_tools": int(available + rented_qty),
                "available_tools": int(available),
                "active_rentals": int(active),
            }

    def all_tools(self):
        with self.connection() as conn:
            return conn.execute(
                "SELECT id, name, available_qty, rate_per_day FROM tools ORDER BY name"
            ).fetchall()

    def active_tools(self):
        with self.connection() as conn:
            return conn.execute(
                """
                SELECT id, name, available_qty, rate_per_day
                FROM tools
                WHERE available_qty > 0
                ORDER BY name
                """
            ).fetchall()

    def add_tool(self, name, available_qty, rate_per_day):
        with self.connection() as conn:
            conn.execute(
                "INSERT INTO tools (name, available_qty, rate_per_day) VALUES (?, ?, ?)",
                (name.strip(), int(available_qty), float(rate_per_day)),
            )

    def update_tool(self, tool_id, name, available_qty, rate_per_day):
        with self.connection() as conn:
            conn.execute(
                """
                UPDATE tools
                SET name = ?, available_qty = ?, rate_per_day = ?
                WHERE id = ?
                """,
                (name.strip(), int(available_qty), float(rate_per_day), int(tool_id)),
            )

    def delete_tool(self, tool_id):
        with self.connection() as conn:
            tool = conn.execute(
                "SELECT name FROM tools WHERE id = ?", (int(tool_id),)
            ).fetchone()
            if not tool:
                raise ValueError("Tool not found.")
            active_count = conn.execute(
                """
                SELECT COUNT(*)
                FROM rentals
                WHERE tool_name = ? AND returned = 0
                """,
                (tool["name"],),
            ).fetchone()[0]
            if active_count:
                raise ValueError("This tool has active rentals and cannot be deleted.")
            conn.execute("DELETE FROM tools WHERE id = ?", (int(tool_id),))

    def rent_tool(self, customer_name, phone, tool_name, quantity, rent_date, return_date):
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        with self.connection() as conn:
            tool = conn.execute(
                "SELECT available_qty FROM tools WHERE name = ?", (tool_name,)
            ).fetchone()
            if not tool:
                raise ValueError("Selected tool was not found.")
            if tool["available_qty"] < quantity:
                raise ValueError("Not enough quantity available.")

            conn.execute(
                "UPDATE tools SET available_qty = available_qty - ? WHERE name = ?",
                (quantity, tool_name),
            )
            conn.execute(
                """
                INSERT INTO rentals (
                    customer_name, phone, tool_name, quantity,
                    rent_date, return_date, returned
                )
                VALUES (?, ?, ?, ?, ?, ?, 0)
                """,
                (
                    customer_name.strip(),
                    phone.strip(),
                    tool_name,
                    quantity,
                    rent_date,
                    return_date,
                ),
            )

    def active_rentals(self, search_text=""):
        return self._rentals(returned=0, search_text=search_text)

    def returned_rentals(self, search_text=""):
        return self._rentals(returned=1, search_text=search_text)

    def tool_rentals(self, tool_name):
        with self.connection() as conn:
            return conn.execute(
                """
                SELECT id, customer_name, phone, tool_name, quantity, rent_date,
                       return_date, actual_return_date, days, amount, returned
                FROM rentals
                WHERE tool_name = ?
                ORDER BY id DESC
                """,
                (tool_name,),
            ).fetchall()

    def _rentals(self, returned, search_text=""):
        query = """
            SELECT id, customer_name, phone, tool_name, quantity, rent_date,
                   return_date, actual_return_date, days, amount, returned
            FROM rentals
            WHERE returned = ?
        """
        params = [int(returned)]
        if search_text.strip():
            query += " AND (customer_name LIKE ? OR phone LIKE ?)"
            term = f"%{search_text.strip()}%"
            params.extend([term, term])
        query += " ORDER BY id DESC"
        with self.connection() as conn:
            return conn.execute(query, params).fetchall()

    def rental_by_id(self, rental_id):
        with self.connection() as conn:
            return conn.execute(
                """
                SELECT id, customer_name, phone, tool_name, quantity, rent_date,
                       return_date, actual_return_date, days, amount, returned
                FROM rentals
                WHERE id = ?
                """,
                (int(rental_id),),
            ).fetchone()

    def tool_rate(self, tool_name):
        with self.connection() as conn:
            row = conn.execute(
                "SELECT rate_per_day FROM tools WHERE name = ?", (tool_name,)
            ).fetchone()
            return float(row["rate_per_day"]) if row else 0.0

    def return_rental(self, rental_id, actual_return_date=None):
        actual_return_date = actual_return_date or date.today().isoformat()
        with self.connection() as conn:
            rental = conn.execute(
                "SELECT * FROM rentals WHERE id = ?", (int(rental_id),)
            ).fetchone()
            if not rental:
                raise ValueError("Rental not found.")
            if rental["returned"]:
                raise ValueError("This rental is already returned.")

            rate_row = conn.execute(
                "SELECT rate_per_day FROM tools WHERE name = ?", (rental["tool_name"],)
            ).fetchone()
            if not rate_row:
                raise ValueError("Tool rate not found. Add the tool again before return.")

            rent_day = datetime.strptime(rental["rent_date"], "%Y-%m-%d").date()
            return_day = datetime.strptime(actual_return_date, "%Y-%m-%d").date()
            days = max(1, (return_day - rent_day).days)
            amount = days * int(rental["quantity"]) * float(rate_row["rate_per_day"])

            conn.execute(
                """
                UPDATE rentals
                SET actual_return_date = ?, days = ?, amount = ?, returned = 1
                WHERE id = ?
                """,
                (actual_return_date, days, amount, int(rental_id)),
            )
            conn.execute(
                "UPDATE tools SET available_qty = available_qty + ? WHERE name = ?",
                (int(rental["quantity"]), rental["tool_name"]),
            )
            return {
                "id": int(rental_id),
                "customer_name": rental["customer_name"],
                "phone": rental["phone"],
                "tool_name": rental["tool_name"],
                "quantity": int(rental["quantity"]),
                "rent_date": rental["rent_date"],
                "return_date": rental["return_date"],
                "actual_return_date": actual_return_date,
                "days": days,
                "amount": amount,
                "returned": 1,
            }

    def undo_return_rental(self, rental_id):
        with self.connection() as conn:
            rental = conn.execute(
                "SELECT * FROM rentals WHERE id = ?", (int(rental_id),)
            ).fetchone()
            if not rental:
                raise ValueError("Rental not found.")
            if not rental["returned"]:
                raise ValueError("This rental is already marked as not returned.")

            tool = conn.execute(
                "SELECT available_qty FROM tools WHERE name = ?",
                (rental["tool_name"],),
            ).fetchone()
            if not tool:
                raise ValueError("Tool not found.")

            available_qty = int(tool["available_qty"])
            quantity = int(rental["quantity"])
            if available_qty < quantity:
                raise ValueError(
                    "Cannot revert this rental because there is not enough available stock."
                )

            conn.execute(
                "UPDATE rentals SET actual_return_date = NULL, days = NULL, amount = NULL, returned = 0 WHERE id = ?",
                (int(rental_id),),
            )
            conn.execute(
                "UPDATE tools SET available_qty = available_qty - ? WHERE name = ?",
                (quantity, rental["tool_name"]),
            )
            return {
                "id": int(rental_id),
                "customer_name": rental["customer_name"],
                "phone": rental["phone"],
                "tool_name": rental["tool_name"],
                "quantity": quantity,
                "rent_date": rental["rent_date"],
                "return_date": rental["return_date"],
                "actual_return_date": None,
                "days": None,
                "amount": None,
                "returned": 0,
            }

    def update_return_date(self, rental_id, actual_return_date):
        with self.connection() as conn:
            rental = conn.execute(
                "SELECT * FROM rentals WHERE id = ?", (int(rental_id),)
            ).fetchone()
            if not rental:
                raise ValueError("Rental not found.")
            if not rental["returned"]:
                raise ValueError("Only returned rentals can be edited here.")

            rent_day = datetime.strptime(rental["rent_date"], "%Y-%m-%d").date()
            new_return_day = datetime.strptime(actual_return_date, "%Y-%m-%d").date()
            if new_return_day < rent_day:
                raise ValueError("Return date cannot be before rent date.")

            rate_row = conn.execute(
                "SELECT rate_per_day FROM tools WHERE name = ?", (rental["tool_name"],)
            ).fetchone()
            if not rate_row:
                raise ValueError("Tool rate not found.")

            days = max(1, (new_return_day - rent_day).days)
            amount = days * int(rental["quantity"]) * float(rate_row["rate_per_day"])
            conn.execute(
                """
                UPDATE rentals
                SET actual_return_date = ?, days = ?, amount = ?
                WHERE id = ?
                """,
                (actual_return_date, days, amount, int(rental_id)),
            )
            return {
                "id": int(rental_id),
                "customer_name": rental["customer_name"],
                "phone": rental["phone"],
                "tool_name": rental["tool_name"],
                "quantity": int(rental["quantity"]),
                "rent_date": rental["rent_date"],
                "return_date": rental["return_date"],
                "actual_return_date": actual_return_date,
                "days": days,
                "amount": amount,
                "returned": 1,
            }
