import csv
from datetime import date, timedelta
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("pharmacy-stock")
DATA = Path(__file__).parent / "data" / "pharmacy_stock.csv"

def load() -> list[dict]:
    with open(DATA, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def save(rows: list[dict]) -> None:
    if not rows:
        return
    with open(DATA, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

@mcp.tool()
def check_stock(item: str, strength: str = "") -> list[dict]:
    """Return stock rows whose item name contains item (and strength, e.g. '500mg', if given)."""
    rows = [r for r in load() if item.lower() in r["item"].lower()]
    if strength:
        clean_s = strength.lower().replace(" ", "")
        rows = [r for r in rows if clean_s in r["strength"].lower().replace(" ", "")]
    return rows

@mcp.tool()
def search_items(query: str) -> list[dict]:
    """Search pharmacy inventory across item name, strength, or dosage form (e.g. 'tablet', 'syrup')."""
    q = query.lower().strip()
    return [
        r for r in load()
        if q in r["item"].lower() or q in r["strength"].lower() or q in r["form"].lower()
    ]

@mcp.tool()
def list_expiring(days: int = 60) -> list[dict]:
    """Return all stock items expiring within the specified number of days from today."""
    cutoff = date.today() + timedelta(days=days)
    expiring = []
    for r in load():
        try:
            exp = date.fromisoformat(r["expiry_date"])
            if exp <= cutoff:
                expiring.append(r)
        except ValueError:
            continue
    return expiring

@mcp.tool()
def record_sale(item: str, strength: str, qty: int) -> str:
    """Record a medication sale and subtract qty from stock. Refuses if qty <= 0 or stock is insufficient."""
    if qty <= 0:
        return f"Sale refused: quantity must be positive (got {qty})."

    rows = load()
    clean_s = strength.lower().replace(" ", "")
    matches = [
        r for r in rows
        if item.lower() in r["item"].lower()
        and (not clean_s or clean_s in r["strength"].lower().replace(" ", ""))
    ]

    if not matches:
        return f"Sale refused: '{item} {strength}' was not found in pharmacy stock."
    if len(matches) > 1:
        names = ", ".join(f"{m['item']} {m['strength']}" for m in matches)
        return f"Sale refused: multiple matches found ({names}). Specify exact item and strength."

    target = matches[0]
    available = int(target["quantity"])
    if qty > available:
        return f"Sale refused: only {available} packs of {target['item']} {target['strength']} in stock (requested {qty})."

    target["quantity"] = str(available - qty)
    save(rows)
    total_ghs = round(qty * float(target["unit_price_ghs"]), 2)
    return (
        f"Sale recorded: {qty} pack(s) of {target['item']} {target['strength']} "
        f"for GHS {total_ghs}. Remaining stock: {target['quantity']}."
    )

if __name__ == "__main__":
    mcp.run()
