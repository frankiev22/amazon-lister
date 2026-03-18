"""Real Amazon SP-API integration.

This module is used when USE_LIVE_API=true in .env.
Requires SP-API credentials to be configured.
"""
import os


class AmazonAPI:
    """Live Amazon SP-API client."""

    def __init__(self):
        from sp_api.api import CatalogItems, ProductPricing, Inventories, ListingsItems
        from sp_api.base import Marketplaces

        self.marketplace = Marketplaces.US
        self.catalog = CatalogItems(marketplace=self.marketplace)
        self.pricing = ProductPricing(marketplace=self.marketplace)
        self.inventory = Inventories(marketplace=self.marketplace)
        self.listings = ListingsItems(marketplace=self.marketplace)

    def lookup_by_upc(self, upc):
        """Look up an ASIN by UPC using the Catalog Items API."""
        try:
            response = self.catalog.search_catalog_items(
                keywords=upc,
                includedData=["identifiers", "summaries", "images"],
                identifiersType="UPC",
                identifiers=[upc],
            )

            items = response.payload.get("items", [])
            if not items:
                return None

            item = items[0]
            asin = item.get("asin", "")
            summaries = item.get("summaries", [{}])
            title = summaries[0].get("itemName", "") if summaries else ""
            images = item.get("images", [{}])
            image = ""
            if images and images[0].get("images"):
                image = images[0]["images"][0].get("link", "")

            return {
                "asin": asin,
                "title": title,
                "image": image,
            }
        except Exception as e:
            print(f"SP-API lookup error for UPC {upc}: {e}")
            return None

    def get_pricing(self, asin):
        """Get pricing data for an ASIN."""
        try:
            response = self.pricing.get_competitive_pricing(asin=asin)
            payload = response.payload

            buy_box_price = 0
            lowest_price = 0
            num_sellers = 0

            if payload:
                product = payload[0] if isinstance(payload, list) else payload
                prices = product.get("Product", {}).get("CompetitivePricing", {}).get("CompetitivePrices", [])
                for price in prices:
                    if price.get("CompetitivePriceId") == "1":  # Buy Box
                        buy_box_price = float(price.get("Price", {}).get("LandedPrice", {}).get("Amount", 0))
                    lowest_offer = price.get("Price", {}).get("ListingPrice", {}).get("Amount", 0)
                    if lowest_offer:
                        lowest_price = min(lowest_price or float("inf"), float(lowest_offer))

                num_sellers = product.get("Product", {}).get("CompetitivePricing", {}).get("NumberOfOfferListings", [{}])
                if isinstance(num_sellers, list) and num_sellers:
                    num_sellers = int(num_sellers[0].get("Count", 0))

            # Estimate fees (15% referral + ~12% FBA for toys)
            referral_fee = round(buy_box_price * 0.15, 2)
            fba_fee = round(buy_box_price * 0.12, 2)

            return {
                "buy_box_price": buy_box_price,
                "lowest_price": lowest_price or buy_box_price,
                "fba_fee": fba_fee,
                "referral_fee": referral_fee,
                "num_sellers": num_sellers if isinstance(num_sellers, int) else 0,
                "sales_rank": 0,  # Would need a separate API call
            }
        except Exception as e:
            print(f"SP-API pricing error for ASIN {asin}: {e}")
            return {
                "buy_box_price": 0, "lowest_price": 0,
                "fba_fee": 0, "referral_fee": 0,
                "num_sellers": 0, "sales_rank": 0,
            }

    def get_my_inventory(self):
        """Get current seller inventory."""
        try:
            # Use the Listings API to get all active listings
            # This is a simplified version - real implementation would paginate
            response = self.inventory.get_inventory_summary_marketplace()
            items = response.payload.get("inventorySummaries", [])
            return [
                {
                    "asin": item.get("asin", ""),
                    "sku": item.get("sellerSku", ""),
                    "price": 0,  # Would need listings API for price
                    "qty": item.get("totalQuantity", 0),
                }
                for item in items
            ]
        except Exception as e:
            print(f"SP-API inventory error: {e}")
            return []

    def add_to_inventory(self, items):
        """Add items to seller inventory via Listings API."""
        results = []
        for item in items:
            try:
                sku = item.get("sku", f"AUTO-{item['asin'][-6:]}")
                self.listings.put_listings_item(
                    sellerId=os.getenv("SP_API_SELLER_ID", ""),
                    sku=sku,
                    body={
                        "productType": "BUILDING_BLOCK_TOYS",
                        "requirements": "LISTING",
                        "attributes": {
                            "condition_type": [{"value": "new_new"}],
                            "merchant_suggested_asin": [{"value": item["asin"]}],
                            "fulfillment_availability": [{
                                "fulfillment_channel_code": "DEFAULT",
                                "quantity": item.get("qty", 1),
                            }],
                            "purchasable_offer": [{
                                "currency": "USD",
                                "our_price": [{"schedule": [{"value_with_tax": item.get("price", 0)}]}],
                            }],
                        },
                    },
                )
                results.append({
                    "asin": item["asin"],
                    "status": "success",
                    "message": f"Added {item.get('title', item['asin'])} to inventory",
                    "sku": sku,
                })
            except Exception as e:
                results.append({
                    "asin": item["asin"],
                    "status": "failed",
                    "message": str(e),
                })
        return results
