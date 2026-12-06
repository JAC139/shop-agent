"""Agent 可以使用的工具：查知识库、查订单、创建工单。"""
import sqlite3

from config import BASE_DIR

DB_PATH = BASE_DIR / "shop.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS orders(
        order_id TEXT PRIMARY KEY, user_id TEXT, product TEXT, status TEXT, signed_date TEXT);
    CREATE TABLE IF NOT EXISTS tickets(
        id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT, reason TEXT);
    INSERT OR IGNORE INTO orders VALUES
        ('A1001','u001','蓝牙耳机','已签收','2026-12-01'),
        ('A1002','u001','机械键盘','运输中',NULL),
        ('A1003','u002','充电宝','已签收','2026-11-10');
    """)
    return conn


def query_order(user_id, order_id):
    # 同时按 user_id 过滤，避免查到别人的订单
    conn = connect()
    row = conn.execute(
        "SELECT order_id, product, status, signed_date FROM orders WHERE order_id=? AND user_id=?",
        (order_id, user_id)).fetchone()
    conn.close()
    if not row:
        return {"error": "没有找到你名下的这个订单"}
    return dict(zip(["order_id", "product", "status", "signed_date"], row))


def create_ticket(order_id, reason):
    conn = connect()
    with conn:
        ticket_id = conn.execute(
            "INSERT INTO tickets(order_id, reason) VALUES(?,?)", (order_id, reason)).lastrowid
    conn.close()
    return ticket_id


def schema(name, description, **params):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object",
                       "properties": {k: {"type": "string", "description": v} for k, v in params.items()},
                       "required": list(params)}}}


TOOL_SCHEMAS = [
    schema("search_knowledge", "查询退换货政策和产品说明", query="要检索的完整问题"),
    schema("query_order", "查询当前用户的订单状态", order_id="订单号，如 A1001"),
    schema("request_ticket", "申请创建售后工单，需要用户确认后才会真正创建",
           order_id="订单号", reason="申请原因"),
]
