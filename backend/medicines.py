
from datetime import datetime
from backend.database import get_connection, fetch_all


def get_medicines(search=""):

    query = """
        SELECT medicine_id, name, category,
               quantity, price, expiry_date, supplier
        FROM medicines
    """

    if search:
        query += """
            WHERE name LIKE ? OR category LIKE ?
        """
        query += " ORDER BY medicine_id DESC"

        value = f"%{search}%"
        return fetch_all(query, (value, value))

    query += " ORDER BY medicine_id DESC"
    return fetch_all(query)


def add_medicine(data):

    name = data.get("name", "").strip()
    category = data.get("category", "").strip()
    quantity_text = data.get("quantity", "").strip()
    price_text = data.get("price", "").strip()
    expiry_date = data.get("expiry_date", "").strip()
    supplier = data.get("supplier", "").strip()

    if not name or not quantity_text or not price_text:
        return False, "Medicine name, quantity and price are required."

    try:
        quantity = int(quantity_text)
        price = float(price_text)

        if quantity < 0 or price < 0:
            return False, "Quantity and price cannot be negative."

        if expiry_date:
            datetime.strptime(expiry_date, "%Y-%m-%d")

    except ValueError:
        return False, "Enter valid quantity, price and expiry date."

    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO medicines (
                    name, category, quantity,
                    price, expiry_date, supplier
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name, category, quantity,
                price, expiry_date or None, supplier
            ))

        if quantity <= 10:
            return True, "Medicine added. Low-stock alert: quantity is 10 or below."

        return True, "Medicine added successfully."

    except Exception as error:
        return False, f"Unable to add medicine: {error}"


def update_medicine(medicine_id, data):

    name = data.get("name", "").strip()
    category = data.get("category", "").strip()
    quantity_text = data.get("quantity", "").strip()
    price_text = data.get("price", "").strip()
    expiry_date = data.get("expiry_date", "").strip()
    supplier = data.get("supplier", "").strip()

    if not name or not quantity_text or not price_text:
        return False, "Name, quantity and price are required."

    try:
        quantity = int(quantity_text)
        price = float(price_text)

        if quantity < 0 or price < 0:
            return False, "Quantity and price cannot be negative."

        if expiry_date:
            datetime.strptime(expiry_date, "%Y-%m-%d")

    except ValueError:
        return False, "Enter valid medicine details."

    try:
        with get_connection() as conn:
            result = conn.execute("""
                UPDATE medicines
                SET name = ?, category = ?, quantity = ?,
                    price = ?, expiry_date = ?, supplier = ?
                WHERE medicine_id = ?
            """, (
                name, category, quantity,
                price, expiry_date or None,
                supplier, medicine_id
            ))

            if result.rowcount == 0:
                return False, "Medicine not found."

        return True, "Medicine updated successfully."

    except Exception as error:
        return False, f"Unable to update medicine: {error}"


def delete_medicine(medicine_id):

    try:
        with get_connection() as conn:
            conn.execute(
                "DELETE FROM medicines WHERE medicine_id = ?",
                (medicine_id,)
            )

        return True, "Medicine deleted successfully."

    except Exception as error:
        return False, f"Unable to delete medicine: {error}"
