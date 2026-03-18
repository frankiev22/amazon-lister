"""Parse distributor inventory files (CSV and Excel)."""
import csv
import io


def parse_inventory_file(file, ext):
    """Parse an uploaded inventory file and return normalized items."""
    if ext == "csv":
        return _parse_csv(file)
    elif ext in ("xlsx", "xls"):
        return _parse_excel(file)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def _parse_csv(file):
    content = file.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    return _normalize_rows(reader)


def _parse_excel(file):
    from openpyxl import load_workbook

    wb = load_workbook(file, read_only=True, data_only=True)
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []

    # First row is headers
    raw_headers = [str(h).strip() if h else "" for h in rows[0]]
    items = []
    for row in rows[1:]:
        if not any(row):
            continue
        row_dict = {}
        for i, header in enumerate(raw_headers):
            val = row[i] if i < len(row) else None
            row_dict[header] = val
        items.append(row_dict)

    wb.close()
    return _normalize_rows(items)


# Common column name variations distributors use
UPC_ALIASES = ["upc", "ean", "barcode", "upc/ean", "upc code", "ean code", "gtin", "item upc"]
NAME_ALIASES = ["name", "product", "description", "item", "title", "product name", "item name", "item description"]
COST_ALIASES = ["cost", "price", "wholesale", "unit cost", "unit price", "wholesale price", "dealer cost", "net price"]
SKU_ALIASES = ["sku", "item #", "item number", "part number", "model", "mfg part", "item no", "catalog #"]
QTY_ALIASES = ["qty", "quantity", "stock", "available", "on hand", "avail", "inventory"]


def _find_column(headers_lower, aliases):
    """Find the first matching column name from a list of aliases."""
    for alias in aliases:
        if alias in headers_lower:
            return headers_lower[alias]
    return None


def _normalize_rows(rows):
    """Normalize rows from any distributor format into our standard format."""
    items = []
    header_map = None

    for row in rows:
        if isinstance(row, dict):
            if header_map is None:
                # Build header mapping on first row
                headers_lower = {}
                for key in row.keys():
                    clean = str(key).strip().lower()
                    headers_lower[clean] = key

                header_map = {
                    "upc": _find_column(headers_lower, UPC_ALIASES),
                    "name": _find_column(headers_lower, NAME_ALIASES),
                    "cost": _find_column(headers_lower, COST_ALIASES),
                    "sku": _find_column(headers_lower, SKU_ALIASES),
                    "qty": _find_column(headers_lower, QTY_ALIASES),
                }

            upc_val = row.get(header_map.get("upc", ""), "") or ""
            name_val = row.get(header_map.get("name", ""), "") or ""
            cost_val = row.get(header_map.get("cost", ""), "") or ""
            sku_val = row.get(header_map.get("sku", ""), "") or ""
            qty_val = row.get(header_map.get("qty", ""), "") or ""

            # Clean UPC - remove any non-numeric chars
            upc_clean = "".join(c for c in str(upc_val) if c.isdigit())

            # Clean cost - extract numeric value
            cost_clean = _parse_cost(cost_val)

            if upc_clean:  # Only include items with a UPC
                items.append({
                    "upc": upc_clean,
                    "name": str(name_val).strip(),
                    "cost": cost_clean,
                    "sku": str(sku_val).strip(),
                    "qty": _parse_int(qty_val),
                })

    return items


def _parse_cost(val):
    """Parse a cost value, handling currency symbols and formatting."""
    if not val:
        return 0.0
    cleaned = str(val).replace("$", "").replace(",", "").strip()
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return 0.0


def _parse_int(val):
    """Parse an integer value."""
    if not val:
        return 0
    try:
        return int(float(str(val).replace(",", "").strip()))
    except (ValueError, TypeError):
        return 0
