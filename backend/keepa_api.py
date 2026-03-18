"""Keepa API integration for historical pricing and sales data.

Keepa provides:
- Historical Buy Box prices and trends
- Sales rank history (to estimate sales velocity)
- Price history (new, used, FBA, FBM)
- Buy Box winner history (who holds it, FBA vs FBM)
- 90-day average prices for when there's no active Buy Box

API docs: https://keepa.com/#!discuss/t/pa-api/
"""
import os
import time
import requests


class KeepaAPI:
    """Keepa API client for historical Amazon product data."""

    BASE_URL = "https://api.keepa.com"

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("KEEPA_API_KEY", "")
        if not self.api_key:
            raise ValueError("Keepa API key required")

    def get_product(self, asin):
        """Get full product data including price history from Keepa.

        Returns a normalized dict with the fields we care about:
        - avg_buy_box_90d: 90-day average Buy Box price
        - avg_fba_90d: 90-day average lowest FBA price
        - avg_sales_rank_90d: 90-day average sales rank
        - buy_box_is_fba: whether current Buy Box winner is FBA
        - has_buy_box: whether there's an active Buy Box
        - lowest_fba_price: current lowest FBA offer
        - lowest_fbm_price: current lowest FBM offer
        - sales_rank_current: current sales rank
        - sales_rank_drops_90d: number of sales rank drops in 90 days (proxy for sales)
        - price_history: condensed price history for charting
        """
        try:
            resp = requests.get(f"{self.BASE_URL}/product", params={
                "key": self.api_key,
                "domain": 1,  # amazon.com
                "asin": asin,
                "history": 1,
                "buybox": 1,
                "stats": 90,  # 90-day stats
                "offers": 20,  # top 20 offers
            }, timeout=15)
            resp.raise_for_status()
            data = resp.json()

            if not data.get("products"):
                return None

            product = data["products"][0]
            stats = product.get("stats", {})
            csv_data = product.get("csv", [])

            # Keepa stores prices in cents, -1 means no data
            def keepa_price(val):
                if val is None or val < 0:
                    return 0
                return round(val / 100, 2)

            # Extract current offer breakdown from the offers data
            offers = product.get("offers", [])
            lowest_fba = None
            lowest_fbm = None
            buy_box_seller_is_fba = None

            for offer in offers:
                if not offer.get("isShippable", True):
                    continue
                price = offer.get("offerCSV", [])
                if not price or len(price) < 2:
                    continue
                # Last price entry (most recent)
                current_price = keepa_price(price[-1])
                if current_price <= 0:
                    continue

                is_fba = offer.get("isFBA", False)
                if is_fba:
                    if lowest_fba is None or current_price < lowest_fba:
                        lowest_fba = current_price
                else:
                    if lowest_fbm is None or current_price < lowest_fbm:
                        lowest_fbm = current_price

                if offer.get("isBuyBoxWinner", False):
                    buy_box_seller_is_fba = is_fba

            # Stats fields: [current, avg, avg30, avg90, avg180, atLow, atHigh, ...]
            # Index 0 = Amazon, 1 = New 3rd party, 2 = Used, 10 = Buy Box, 11 = New FBA
            buy_box_stats = stats.get("buyBoxPrice", [-1] * 7) if stats else [-1] * 7
            new_fba_stats = stats.get("newFBA", [-1] * 7) if stats else [-1] * 7
            sales_rank_stats = stats.get("salesRank", [-1] * 7) if stats else [-1] * 7

            # Count sales rank drops in 90 days (each drop ~ 1 sale)
            sales_rank_drops = stats.get("salesRankDrops90", 0) if stats else 0

            has_buy_box = keepa_price(buy_box_stats[0]) > 0 if buy_box_stats else False

            return {
                "has_buy_box": has_buy_box,
                "buy_box_current": keepa_price(buy_box_stats[0]) if buy_box_stats else 0,
                "buy_box_avg_90d": keepa_price(buy_box_stats[3]) if len(buy_box_stats) > 3 else 0,
                "buy_box_is_fba": buy_box_seller_is_fba,
                "lowest_fba_price": lowest_fba or keepa_price(new_fba_stats[0]) if new_fba_stats else 0,
                "lowest_fba_avg_90d": keepa_price(new_fba_stats[3]) if len(new_fba_stats) > 3 else 0,
                "lowest_fbm_price": lowest_fbm or 0,
                "sales_rank_current": max(0, sales_rank_stats[0]) if sales_rank_stats else 0,
                "sales_rank_avg_90d": max(0, sales_rank_stats[3]) if len(sales_rank_stats) > 3 else 0,
                "sales_rank_drops_90d": sales_rank_drops,
                "est_monthly_sales": sales_rank_drops,  # rough proxy
            }

        except requests.exceptions.RequestException as e:
            print(f"Keepa API error for {asin}: {e}")
            return None

    def get_products_bulk(self, asins):
        """Look up multiple ASINs at once (up to 100 per request)."""
        results = {}
        # Keepa allows up to 100 ASINs per request
        for i in range(0, len(asins), 100):
            batch = asins[i:i+100]
            try:
                resp = requests.get(f"{self.BASE_URL}/product", params={
                    "key": self.api_key,
                    "domain": 1,
                    "asin": ",".join(batch),
                    "history": 1,
                    "buybox": 1,
                    "stats": 90,
                    "offers": 20,
                }, timeout=30)
                resp.raise_for_status()
                data = resp.json()

                for product in data.get("products", []):
                    asin = product.get("asin", "")
                    if asin:
                        # Process same as single product
                        results[asin] = self._process_product(product)

            except requests.exceptions.RequestException as e:
                print(f"Keepa bulk error for batch starting at {i}: {e}")

        return results

    def _process_product(self, product):
        """Process a single Keepa product response into our format."""
        stats = product.get("stats", {})

        def keepa_price(val):
            if val is None or val < 0:
                return 0
            return round(val / 100, 2)

        offers = product.get("offers", [])
        lowest_fba = None
        lowest_fbm = None
        buy_box_seller_is_fba = None

        for offer in offers:
            if not offer.get("isShippable", True):
                continue
            price = offer.get("offerCSV", [])
            if not price or len(price) < 2:
                continue
            current_price = keepa_price(price[-1])
            if current_price <= 0:
                continue

            is_fba = offer.get("isFBA", False)
            if is_fba:
                if lowest_fba is None or current_price < lowest_fba:
                    lowest_fba = current_price
            else:
                if lowest_fbm is None or current_price < lowest_fbm:
                    lowest_fbm = current_price

            if offer.get("isBuyBoxWinner", False):
                buy_box_seller_is_fba = is_fba

        buy_box_stats = stats.get("buyBoxPrice", [-1] * 7) if stats else [-1] * 7
        new_fba_stats = stats.get("newFBA", [-1] * 7) if stats else [-1] * 7
        sales_rank_stats = stats.get("salesRank", [-1] * 7) if stats else [-1] * 7
        sales_rank_drops = stats.get("salesRankDrops90", 0) if stats else 0

        has_buy_box = keepa_price(buy_box_stats[0]) > 0 if buy_box_stats else False

        return {
            "has_buy_box": has_buy_box,
            "buy_box_current": keepa_price(buy_box_stats[0]) if buy_box_stats else 0,
            "buy_box_avg_90d": keepa_price(buy_box_stats[3]) if len(buy_box_stats) > 3 else 0,
            "buy_box_is_fba": buy_box_seller_is_fba,
            "lowest_fba_price": lowest_fba or (keepa_price(new_fba_stats[0]) if new_fba_stats else 0),
            "lowest_fba_avg_90d": keepa_price(new_fba_stats[3]) if len(new_fba_stats) > 3 else 0,
            "lowest_fbm_price": lowest_fbm or 0,
            "sales_rank_current": max(0, sales_rank_stats[0]) if sales_rank_stats else 0,
            "sales_rank_avg_90d": max(0, sales_rank_stats[3]) if len(sales_rank_stats) > 3 else 0,
            "sales_rank_drops_90d": sales_rank_drops,
            "est_monthly_sales": sales_rank_drops,
        }
