# Backend/llm_tools.py
from sqlalchemy.orm import Session
from google.generativeai.types import Tool

# ----------------- ACTUAL PYTHON FUNCTIONS -----------------

def search_products_tool(db: Session, query: str, category: str = None):
    """
    Search for products in the database by query and optional category.
    Returns a list of product dicts.
    """
    products = db.execute(
        "SELECT name, description, price, category, image_url, product_url, return_policy "
        "FROM products WHERE name LIKE :query",
        {"query": f"%{query}%"}
    ).fetchall()

    return [dict(row) for row in products]


def recommend_products_tool(db: Session, user_id: int):
    """
    Recommend products for a user (e.g., based on last order category).
    """
    last_order = db.execute(
        "SELECT category FROM orders WHERE user_id = :uid ORDER BY created_at DESC LIMIT 1",
        {"uid": user_id}
    ).fetchone()

    if not last_order:
        return []

    products = db.execute(
        "SELECT name, description, price, category, image_url, product_url, return_policy "
        "FROM products WHERE category = :cat LIMIT 5",
        {"cat": last_order.category}
    ).fetchall()

    return [dict(row) for row in products]


def track_order_tool(db: Session, order_id: str):
    """
    Track the status of an order.
    """
    order = db.execute(
        "SELECT order_id, status, estimated_delivery FROM orders WHERE order_id = :oid",
        {"oid": order_id}
    ).fetchone()

    return dict(order) if order else {"error": "Order not found"}


def place_order_tool(db: Session, user_id: int, product_id: int, quantity: int = 1):
    """
    Place an order for a product.
    Defaults to quantity=1 if not provided by Gemini.
    """
    if quantity is None:
        quantity = 1

    db.execute(
        "INSERT INTO orders (user_id, product_id, quantity, status) VALUES (:uid, :pid, :qty, 'Pending')",
        {"uid": user_id, "pid": product_id, "qty": quantity}
    )
    db.commit()

    return {"message": "Order placed successfully", "product_id": product_id, "quantity": quantity}


# ----------------- GEMINI TOOL SCHEMAS -----------------

search_products_schema = Tool(
    function_declarations=[{
        "name": "search_products_tool",
        "description": "Search for products in the database",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search term for products"},
                "category": {"type": "string", "description": "Optional product category"}
            },
            "required": ["query"]
        }
    }]
)

recommend_products_schema = Tool(
    function_declarations=[{
        "name": "recommend_products_tool",
        "description": "Recommend products for a user",
        "parameters": {
            "type": "object",
            "properties": {
                "user_id": {"type": "integer", "description": "The ID of the user"}
            },
            "required": ["user_id"]
        }
    }]
)

track_order_schema = Tool(
    function_declarations=[{
        "name": "track_order_tool",
        "description": "Track the status of an order",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Unique order ID"}
            },
            "required": ["order_id"]
        }
    }]
)

place_order_schema = Tool(
    function_declarations=[{
        "name": "place_order_tool",
        "description": "Place an order for a product",
        "parameters": {
            "type": "object",
            "properties": {
                "user_id": {"type": "integer"},
                "product_id": {"type": "integer"},
                "quantity": {"type": "integer"}  # ✅ no default here
            },
            "required": ["user_id", "product_id"]
        }
    }]
)

# ----------------- TOOL LIST + FUNCTION MAP -----------------

TOOL_SCHEMAS = [
    search_products_schema,
    recommend_products_schema,
    track_order_schema,
    place_order_schema,
]

TOOL_FUNCTIONS = {
    "search_products_tool": search_products_tool,
    "recommend_products_tool": recommend_products_tool,
    "track_order_tool": track_order_tool,
    "place_order_tool": place_order_tool,
}
