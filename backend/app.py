from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

from mock_api import MockAmazonAPI
from inventory_parser import parse_inventory_file

# Start with mock API — switches to live when credentials are provided
amazon = MockAmazonAPI()
api_mode = "demo"


def get_api():
    """Get the current API client (mock or live)."""
    return amazon


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "mode": api_mode,
    })


@app.route("/api/connect", methods=["POST"])
def connect_api():
    """Connect to Amazon SP-API with provided credentials."""
    global amazon, api_mode

    data = request.get_json()
    if not data:
        return jsonify({"error": "No credentials provided"}), 400

    refresh_token = data.get("refresh_token", "").strip()
    client_id = data.get("client_id", "").strip()
    client_secret = data.get("client_secret", "").strip()
    seller_id = data.get("seller_id", "").strip()

    if not all([refresh_token, client_id, client_secret]):
        return jsonify({"error": "Missing required credentials (refresh_token, client_id, client_secret)"}), 400

    try:
        # Set env vars for sp-api library
        os.environ["SP_API_REFRESH_TOKEN"] = refresh_token
        os.environ["LWA_APP_ID"] = client_id
        os.environ["LWA_CLIENT_SECRET"] = client_secret
        if seller_id:
            os.environ["SP_API_SELLER_ID"] = seller_id

        from amazon_api import AmazonAPI
        amazon = AmazonAPI()
        api_mode = "live"

        return jsonify({
            "status": "connected",
            "mode": "live",
            "message": "Successfully connected to Amazon SP-API",
        })
    except Exception as e:
        # Fall back to demo mode
        amazon = MockAmazonAPI()
        api_mode = "demo"
        return jsonify({
            "error": f"Failed to connect: {str(e)}",
            "mode": "demo",
        }), 400


@app.route("/api/disconnect", methods=["POST"])
def disconnect_api():
    """Switch back to demo mode."""
    global amazon, api_mode
    amazon = MockAmazonAPI()
    api_mode = "demo"

    # Clear env vars
    for key in ["SP_API_REFRESH_TOKEN", "LWA_APP_ID", "LWA_CLIENT_SECRET", "SP_API_SELLER_ID"]:
        os.environ.pop(key, None)

    return jsonify({"status": "disconnected", "mode": "demo"})


@app.route("/api/upload", methods=["POST"])
def upload_inventory():
    """Upload a distributor inventory file (CSV or Excel)."""
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No file selected"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ("csv", "xlsx", "xls"):
        return jsonify({"error": "Unsupported file type. Use CSV or Excel."}), 400

    try:
        items = parse_inventory_file(file, ext)
        return jsonify({
            "items": items,
            "count": len(items),
            "filename": file.filename,
        })
    except Exception as e:
        return jsonify({"error": f"Failed to parse file: {str(e)}"}), 400


@app.route("/api/lookup", methods=["POST"])
def lookup_asins():
    """Look up ASINs from UPCs and get pricing data."""
    data = request.get_json()
    if not data or "items" not in data:
        return jsonify({"error": "No items provided"}), 400

    api = get_api()
    items = data["items"]
    results = []

    for item in items:
        upc = item.get("upc", "")
        if not upc:
            continue

        asin_data = api.lookup_by_upc(upc)
        if not asin_data:
            results.append({
                **item,
                "status": "not_found",
                "asin": None,
            })
            continue

        pricing = api.get_pricing(asin_data["asin"])

        wholesale_cost = float(item.get("cost", 0))
        buy_box_price = pricing.get("buy_box_price", 0)
        fba_fee = pricing.get("fba_fee", 0)
        referral_fee = pricing.get("referral_fee", 0)
        total_fees = fba_fee + referral_fee
        profit = buy_box_price - wholesale_cost - total_fees
        margin = (profit / buy_box_price * 100) if buy_box_price > 0 else 0

        results.append({
            **item,
            "status": "found",
            "asin": asin_data["asin"],
            "title": asin_data.get("title", ""),
            "image": asin_data.get("image", ""),
            "buy_box_price": round(buy_box_price, 2),
            "lowest_price": round(pricing.get("lowest_price", 0), 2),
            "fba_fee": round(fba_fee, 2),
            "referral_fee": round(referral_fee, 2),
            "total_fees": round(total_fees, 2),
            "profit": round(profit, 2),
            "margin": round(margin, 1),
            "num_sellers": pricing.get("num_sellers", 0),
            "sales_rank": pricing.get("sales_rank", 0),
        })

    return jsonify({
        "results": results,
        "found": sum(1 for r in results if r["status"] == "found"),
        "not_found": sum(1 for r in results if r["status"] == "not_found"),
    })


@app.route("/api/existing-inventory", methods=["GET"])
def get_existing_inventory():
    """Get current seller inventory ASINs."""
    api = get_api()
    inventory = api.get_my_inventory()
    return jsonify({
        "asins": [item["asin"] for item in inventory],
        "inventory": inventory,
        "count": len(inventory),
    })


@app.route("/api/add-listings", methods=["POST"])
def add_listings():
    """Add selected items to seller inventory."""
    data = request.get_json()
    if not data or "items" not in data:
        return jsonify({"error": "No items provided"}), 400

    api = get_api()
    items = data["items"]
    results = api.add_to_inventory(items)

    return jsonify({
        "results": results,
        "added": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "failed"),
    })


@app.route("/api/generate-flat-file", methods=["POST"])
def generate_flat_file():
    """Generate a flat file for bulk upload to Seller Central."""
    data = request.get_json()
    if not data or "items" not in data:
        return jsonify({"error": "No items provided"}), 400

    from flat_file import generate_flat_file_csv
    csv_content = generate_flat_file_csv(data["items"])

    return jsonify({
        "csv": csv_content,
        "count": len(data["items"]),
    })


if __name__ == "__main__":
    print(f"\n  Amazon Lister API running in DEMO mode")
    print(f"  http://localhost:5000\n")
    app.run(debug=True, port=5000)
