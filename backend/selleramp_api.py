"""SellerAmp SAS API integration for product analysis.

SellerAmp provides:
- Detailed offer breakdown (FBA vs FBM sellers, prices)
- Lowest FBA/FBM offer with seller info
- Buy Box analysis (who has it, FBA or FBM)
- ROI/profit calculations
- Hazmat/IP/restriction alerts

API docs: https://sas.selleramp.com/api/docs
"""
import os
import requests


class SellerAmpAPI:
    """SellerAmp SAS API client for product research data."""

    BASE_URL = "https://sas.selleramp.com/api/v1"

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("SELLERAMP_API_KEY", "")
        if not self.api_key:
            raise ValueError("SellerAmp API key required")

    def analyze_product(self, asin, cost=0):
        """Analyze a product by ASIN.

        Returns offer breakdown, Buy Box info, and pricing intelligence.
        """
        try:
            resp = requests.get(f"{self.BASE_URL}/products/{asin}", params={
                "api_key": self.api_key,
                "cost": cost,
            }, timeout=15)
            resp.raise_for_status()
            data = resp.json()

            if not data or "error" in data:
                return None

            # Extract what we need
            buy_box = data.get("buy_box", {})
            offers = data.get("offers", {})
            fba_offers = offers.get("fba", [])
            fbm_offers = offers.get("fbm", [])

            # Find lowest FBA offer
            lowest_fba = None
            lowest_fba_seller = None
            for offer in fba_offers:
                price = offer.get("price", 0)
                if price > 0 and (lowest_fba is None or price < lowest_fba):
                    lowest_fba = price
                    lowest_fba_seller = offer.get("seller_name", "Unknown")

            # Find lowest FBM offer
            lowest_fbm = None
            lowest_fbm_seller = None
            for offer in fbm_offers:
                price = offer.get("price", 0)
                if price > 0 and (lowest_fbm is None or price < lowest_fbm):
                    lowest_fbm = price
                    lowest_fbm_seller = offer.get("seller_name", "Unknown")

            buy_box_price = buy_box.get("price", 0)
            buy_box_is_fba = buy_box.get("is_fba", None)
            buy_box_seller = buy_box.get("seller_name", "")

            return {
                "buy_box_price": buy_box_price,
                "buy_box_is_fba": buy_box_is_fba,
                "buy_box_seller": buy_box_seller,
                "has_buy_box": buy_box_price > 0,
                "lowest_fba_price": lowest_fba,
                "lowest_fba_seller": lowest_fba_seller,
                "lowest_fbm_price": lowest_fbm,
                "lowest_fbm_seller": lowest_fbm_seller,
                "fba_offer_count": len(fba_offers),
                "fbm_offer_count": len(fbm_offers),
                "total_offer_count": len(fba_offers) + len(fbm_offers),
                "is_hazmat": data.get("is_hazmat", False),
                "is_ip_complaint": data.get("is_ip_complaint", False),
                "is_restricted": data.get("is_restricted", False),
                "category": data.get("category", ""),
                "sales_rank": data.get("sales_rank", 0),
            }

        except requests.exceptions.RequestException as e:
            print(f"SellerAmp API error for {asin}: {e}")
            return None
