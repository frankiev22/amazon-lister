from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

from mock_api import MockAmazonAPI, MockKeepaAPI, MockSellerAmpAPI
from inventory_parser import parse_inventory_file
from pricing_engine import calculate_smart_price

# Start with mock APIs — switch to live when credentials are provided
amazon = MockAmazonAPI()
keepa = MockKeepaAPI()
selleramp = MockSellerAmpAPI()
api_mode = "demo"
keepa_mode = "demo"
selleramp_mode = "demo"


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "mode": api_mode,
        "keepa": keepa_mode,
        "selleramp": selleramp_mode,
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
        amazon = MockAmazonAPI()
        api_mode = "demo"
        return jsonify({"error": f"Failed to connect: {str(e)}", "mode": "demo"}), 400


@app.route("/api/disconnect", methods=["POST"])
def disconnect_api():
    """Switch back to demo mode."""
    global amazon, api_mode
    amazon = MockAmazonAPI()
    api_mode = "demo"
    for key in ["SP_API_REFRESH_TOKEN", "LWA_APP_ID", "LWA_CLIENT_SECRET", "SP_API_SELLER_ID"]:
        os.environ.pop(key, None)
    return jsonify({"status": "disconnected", "mode": "demo"})


@app.route("/api/connect-keepa", methods=["POST"])
def connect_keepa():
    """Connect to Keepa API."""
    global keepa, keepa_mode

    data = request.get_json()
    api_key = data.get("api_key", "").strip() if data else ""
    if not api_key:
        return jsonify({"error": "No API key provided"}), 400

    try:
        from keepa_api import KeepaAPI
        keepa = KeepaAPI(api_key=api_key)
        keepa_mode = "live"
        return jsonify({"status": "connected", "mode": "live", "message": "Keepa API connected"})
    except Exception as e:
        keepa = MockKeepaAPI()
        keepa_mode = "demo"
        return jsonify({"error": f"Failed to connect: {str(e)}"}), 400


@app.route("/api/disconnect-keepa", methods=["POST"])
def disconnect_keepa():
    global keepa, keepa_mode
    keepa = MockKeepaAPI()
    keepa_mode = "demo"
    return jsonify({"status": "disconnected", "mode": "demo"})


@app.route("/api/connect-selleramp", methods=["POST"])
def connect_selleramp():
    """Connect to SellerAmp SAS API."""
    global selleramp, selleramp_mode

    data = request.get_json()
    api_key = data.get("api_key", "").strip() if data else ""
    if not api_key:
        return jsonify({"error": "No API key provided"}), 400

    try:
        from selleramp_api import SellerAmpAPI
        selleramp = SellerAmpAPI(api_key=api_key)
        selleramp_mode = "live"
        return jsonify({"status": "connected", "mode": "live", "message": "SellerAmp API connected"})
    except Exception as e:
        selleramp = MockSellerAmpAPI()
        selleramp_mode = "demo"
        return jsonify({"error": f"Failed to connect: {str(e)}"}), 400


@app.route("/api/disconnect-selleramp", methods=["POST"])
def disconnect_selleramp():
    global selleramp, selleramp_mode
    selleramp = MockSellerAmpAPI()
    selleramp_mode = "demo"
    return jsonify({"status": "disconnected", "mode": "demo"})


@app.route("/api/upload", methods=["POST"])
def upload_inventory():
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
        return jsonify({"items": items, "count": len(items), "filename": file.filename})
    except Exception as e:
        return jsonify({"error": f"Failed to parse file: {str(e)}"}), 400


@app.route("/api/lookup", methods=["POST"])
def lookup_asins():
    """Look up ASINs, get pricing from all sources, apply smart pricing rules."""
    data = request.get_json()
    if not data or "items" not in data:
        return jsonify({"error": "No items provided"}), 400

    items = data["items"]
    results = []

    for item in items:
        upc = item.get("upc", "")
        if not upc:
            continue

        # Step 1: Look up ASIN from UPC
        asin_data = amazon.lookup_by_upc(upc)
        if not asin_data:
            results.append({**item, "status": "not_found", "asin": None})
            continue

        asin = asin_data["asin"]
        wholesale_cost = float(item.get("cost", 0))

        # Step 2: Get base pricing from SP-API
        base_pricing = amazon.get_pricing(asin)

        # Step 3: Get Keepa historical data
        keepa_data = None
        try:
            keepa_data = keepa.get_product(asin)
        except Exception as e:
            print(f"Keepa error for {asin}: {e}")

        # Step 4: Get SellerAmp offer breakdown
        sa_data = None
        try:
            sa_data = selleramp.analyze_product(asin, cost=wholesale_cost)
        except Exception as e:
            print(f"SellerAmp error for {asin}: {e}")

        # Step 5: Run smart pricing engine
        smart = calculate_smart_price(
            base_pricing=base_pricing,
            keepa_data=keepa_data,
            selleramp_data=sa_data,
            wholesale_cost=wholesale_cost,
        )

        results.append({
            **item,
            "status": "found",
            "asin": asin,
            "title": asin_data.get("title", ""),
            "image": asin_data.get("image", ""),
            # Smart pricing results
            "recommended_price": smart["recommended_price"],
            "pricing_strategy": smart["pricing_strategy"],
            "pricing_flags": smart["pricing_flags"],
            # Buy Box info
            "buy_box_price": smart["buy_box_price"],
            "has_buy_box": smart["has_buy_box"],
            "buy_box_is_fba": smart["buy_box_is_fba"],
            "buy_box_seller": smart["buy_box_seller"],
            # Offer breakdown
            "lowest_fba_price": smart["lowest_fba_price"],
            "lowest_fba_seller": smart["lowest_fba_seller"],
            "lowest_fbm_price": smart["lowest_fbm_price"],
            "lowest_fbm_seller": smart["lowest_fbm_seller"],
            "fba_offer_count": smart["fba_offer_count"],
            "fbm_offer_count": smart["fbm_offer_count"],
            # Historical
            "buy_box_avg_90d": smart["buy_box_avg_90d"],
            "lowest_fba_avg_90d": smart["lowest_fba_avg_90d"],
            "sales_rank_current": smart["sales_rank_current"],
            "sales_rank_avg_90d": smart["sales_rank_avg_90d"],
            "sales_rank_drops_90d": smart["sales_rank_drops_90d"],
            "est_monthly_sales": smart["est_monthly_sales"],
            # Financials
            "fba_fee": smart["fba_fee"],
            "referral_fee": smart["referral_fee"],
            "total_fees": smart["total_fees"],
            "profit": smart["profit"],
            "margin": smart["margin"],
            # Alerts
            "is_hazmat": smart["is_hazmat"],
            "is_ip_complaint": smart["is_ip_complaint"],
            "is_restricted": smart["is_restricted"],
            # Legacy
            "num_sellers": base_pricing.get("num_sellers", 0),
            "sales_rank": smart["sales_rank_current"],
        })

    return jsonify({
        "results": results,
        "found": sum(1 for r in results if r["status"] == "found"),
        "not_found": sum(1 for r in results if r["status"] == "not_found"),
    })


@app.route("/api/existing-inventory", methods=["GET"])
def get_existing_inventory():
    inventory = amazon.get_my_inventory()
    return jsonify({
        "asins": [item["asin"] for item in inventory],
        "inventory": inventory,
        "count": len(inventory),
    })


@app.route("/api/add-listings", methods=["POST"])
def add_listings():
    data = request.get_json()
    if not data or "items" not in data:
        return jsonify({"error": "No items provided"}), 400
    results = amazon.add_to_inventory(data["items"])
    return jsonify({
        "results": results,
        "added": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "failed"),
    })


@app.route("/api/generate-flat-file", methods=["POST"])
def generate_flat_file():
    data = request.get_json()
    if not data or "items" not in data:
        return jsonify({"error": "No items provided"}), 400
    from flat_file import generate_flat_file_csv
    csv_content = generate_flat_file_csv(data["items"])
    return jsonify({"csv": csv_content, "count": len(data["items"])})


if __name__ == "__main__":
    print(f"\n  Amazon Lister API running in DEMO mode")
    print(f"  http://localhost:5000\n")
    app.run(debug=True, port=5000)
