"""Smart pricing engine.

Applies pricing rules based on Buy Box status and offer data:

1. Active Buy Box held by FBA seller → match Buy Box price
2. Active Buy Box held by FBM seller → price $0.01 below lowest FBA offer
3. No active Buy Box → use 90-day avg Buy Box price from Keepa, flag it

Also flags warnings and calculates final recommended price + profit.
"""


def calculate_smart_price(base_pricing, keepa_data=None, selleramp_data=None, wholesale_cost=0):
    """Calculate the recommended selling price using all available data.

    Args:
        base_pricing: dict from SP-API with buy_box_price, lowest_price, etc.
        keepa_data: dict from Keepa with historical data (optional)
        selleramp_data: dict from SellerAmp with offer breakdown (optional)
        wholesale_cost: float, the wholesale cost of the item

    Returns:
        dict with recommended_price, pricing_strategy, flags, and full breakdown
    """
    result = {
        "recommended_price": 0,
        "pricing_strategy": "unknown",
        "pricing_flags": [],
        # Buy Box info
        "has_buy_box": True,
        "buy_box_price": base_pricing.get("buy_box_price", 0),
        "buy_box_is_fba": None,
        "buy_box_seller": "",
        # Offer breakdown
        "lowest_fba_price": 0,
        "lowest_fba_seller": "",
        "lowest_fbm_price": 0,
        "lowest_fbm_seller": "",
        "fba_offer_count": 0,
        "fbm_offer_count": 0,
        # Keepa historical
        "buy_box_avg_90d": 0,
        "lowest_fba_avg_90d": 0,
        "sales_rank_current": base_pricing.get("sales_rank", 0),
        "sales_rank_avg_90d": 0,
        "sales_rank_drops_90d": 0,
        "est_monthly_sales": 0,
        # Alerts
        "is_hazmat": False,
        "is_ip_complaint": False,
        "is_restricted": False,
    }

    # Layer in SellerAmp data (offer breakdown, Buy Box analysis)
    if selleramp_data:
        result["buy_box_is_fba"] = selleramp_data.get("buy_box_is_fba")
        result["buy_box_seller"] = selleramp_data.get("buy_box_seller", "")
        result["has_buy_box"] = selleramp_data.get("has_buy_box", result["buy_box_price"] > 0)
        result["lowest_fba_price"] = selleramp_data.get("lowest_fba_price") or 0
        result["lowest_fba_seller"] = selleramp_data.get("lowest_fba_seller", "")
        result["lowest_fbm_price"] = selleramp_data.get("lowest_fbm_price") or 0
        result["lowest_fbm_seller"] = selleramp_data.get("lowest_fbm_seller", "")
        result["fba_offer_count"] = selleramp_data.get("fba_offer_count", 0)
        result["fbm_offer_count"] = selleramp_data.get("fbm_offer_count", 0)
        result["is_hazmat"] = selleramp_data.get("is_hazmat", False)
        result["is_ip_complaint"] = selleramp_data.get("is_ip_complaint", False)
        result["is_restricted"] = selleramp_data.get("is_restricted", False)

        if selleramp_data.get("sales_rank"):
            result["sales_rank_current"] = selleramp_data["sales_rank"]

    # Layer in Keepa data (historical pricing, sales velocity)
    if keepa_data:
        result["buy_box_avg_90d"] = keepa_data.get("buy_box_avg_90d", 0)
        result["lowest_fba_avg_90d"] = keepa_data.get("lowest_fba_avg_90d", 0)
        result["sales_rank_avg_90d"] = keepa_data.get("sales_rank_avg_90d", 0)
        result["sales_rank_drops_90d"] = keepa_data.get("sales_rank_drops_90d", 0)
        result["est_monthly_sales"] = keepa_data.get("est_monthly_sales", 0)

        # Keepa can also tell us about Buy Box and FBA
        if result["buy_box_is_fba"] is None:
            result["buy_box_is_fba"] = keepa_data.get("buy_box_is_fba")
        if not result["has_buy_box"]:
            result["has_buy_box"] = keepa_data.get("has_buy_box", False)
        if not result["lowest_fba_price"] and keepa_data.get("lowest_fba_price"):
            result["lowest_fba_price"] = keepa_data["lowest_fba_price"]
        if not result["lowest_fbm_price"] and keepa_data.get("lowest_fbm_price"):
            result["lowest_fbm_price"] = keepa_data["lowest_fbm_price"]
        if result["sales_rank_current"] == 0:
            result["sales_rank_current"] = keepa_data.get("sales_rank_current", 0)

    # --- PRICING RULES ---

    buy_box_price = result["buy_box_price"]
    has_buy_box = result["has_buy_box"] and buy_box_price > 0
    buy_box_is_fba = result["buy_box_is_fba"]
    lowest_fba = result["lowest_fba_price"]
    avg_90d = result["buy_box_avg_90d"]

    if has_buy_box and buy_box_is_fba is True:
        # RULE 1: Buy Box is FBA → match Buy Box price
        result["recommended_price"] = buy_box_price
        result["pricing_strategy"] = "match_buy_box"

    elif has_buy_box and buy_box_is_fba is False:
        # RULE 2: Buy Box is FBM → undercut lowest FBA by $0.01
        if lowest_fba and lowest_fba > 0:
            result["recommended_price"] = round(lowest_fba - 0.01, 2)
            result["pricing_strategy"] = "undercut_fba"
            result["pricing_flags"].append("buy_box_is_fbm")
        else:
            # No FBA offers at all — match Buy Box
            result["recommended_price"] = buy_box_price
            result["pricing_strategy"] = "match_buy_box"
            result["pricing_flags"].append("buy_box_is_fbm")
            result["pricing_flags"].append("no_fba_offers")

    elif not has_buy_box:
        # RULE 3: No active Buy Box → use historical data
        result["pricing_flags"].append("no_buy_box")

        if avg_90d and avg_90d > 0:
            # Use 90-day average Buy Box price
            result["recommended_price"] = avg_90d
            result["pricing_strategy"] = "historical_avg"
            result["pricing_flags"].append("using_90d_avg")
        elif lowest_fba and lowest_fba > 0:
            # Fall back to lowest FBA
            result["recommended_price"] = round(lowest_fba - 0.01, 2)
            result["pricing_strategy"] = "undercut_fba"
        elif result["lowest_fba_avg_90d"] and result["lowest_fba_avg_90d"] > 0:
            # Fall back to 90-day avg FBA
            result["recommended_price"] = result["lowest_fba_avg_90d"]
            result["pricing_strategy"] = "historical_fba_avg"
            result["pricing_flags"].append("using_90d_fba_avg")
        else:
            # No data at all
            result["recommended_price"] = base_pricing.get("lowest_price", 0)
            result["pricing_strategy"] = "fallback_lowest"
            result["pricing_flags"].append("insufficient_data")

    else:
        # Buy Box exists but we don't know if it's FBA or FBM
        # Default to matching Buy Box
        result["recommended_price"] = buy_box_price
        result["pricing_strategy"] = "match_buy_box"
        result["pricing_flags"].append("unknown_fulfillment")

    # --- ALERTS ---

    if result["is_hazmat"]:
        result["pricing_flags"].append("hazmat")
    if result["is_ip_complaint"]:
        result["pricing_flags"].append("ip_risk")
    if result["is_restricted"]:
        result["pricing_flags"].append("restricted")

    # --- PROFIT CALCULATION ---
    rec_price = result["recommended_price"]
    if rec_price > 0:
        fba_fee = round(rec_price * 0.12, 2)
        referral_fee = round(rec_price * 0.15, 2)
        result["fba_fee"] = fba_fee
        result["referral_fee"] = referral_fee
        result["total_fees"] = round(fba_fee + referral_fee, 2)
        result["profit"] = round(rec_price - wholesale_cost - fba_fee - referral_fee, 2)
        result["margin"] = round((result["profit"] / rec_price * 100), 1) if rec_price > 0 else 0
    else:
        result["fba_fee"] = 0
        result["referral_fee"] = 0
        result["total_fees"] = 0
        result["profit"] = 0
        result["margin"] = 0

    return result
