"""Mock Amazon API for demo/presentation mode.

Returns realistic LEGO set data with FBA/FBM offer breakdown
so the app looks functional before SP-API credentials are set up.
"""
import random
import hashlib


# Real LEGO sets with realistic pricing data including FBA/FBM breakdown
LEGO_CATALOG = {
    "673419388924": {
        "asin": "B0BV6HP8VM",
        "title": "LEGO Icons Orchid 10311 Building Set for Adults",
        "image": "https://m.media-amazon.com/images/I/81mL+AJ2SmL._AC_SL1500_.jpg",
        "buy_box": 49.99, "buy_box_is_fba": True, "lowest_fba": 49.99, "lowest_fbm": 46.50,
        "rank": 142, "sellers": 28, "fba_sellers": 18, "fbm_sellers": 10,
        "avg_90d": 48.50, "avg_fba_90d": 49.20, "rank_drops_90d": 420,
    },
    "673419375818": {
        "asin": "B0BKR9C3Q4",
        "title": "LEGO Star Wars Millennium Falcon 75375",
        "image": "https://m.media-amazon.com/images/I/81xb-sIzSQL._AC_SL1500_.jpg",
        "buy_box": 84.99, "buy_box_is_fba": True, "lowest_fba": 84.99, "lowest_fbm": 79.99,
        "rank": 87, "sellers": 35, "fba_sellers": 22, "fbm_sellers": 13,
        "avg_90d": 82.00, "avg_fba_90d": 83.50, "rank_drops_90d": 680,
    },
    "673419390095": {
        "asin": "B0C1J3YFGN",
        "title": "LEGO Technic Bugatti Bolide 42151",
        "image": "https://m.media-amazon.com/images/I/71Gs+MOkRaL._AC_SL1500_.jpg",
        # FBM seller has Buy Box — triggers Rule 2 (undercut lowest FBA)
        "buy_box": 42.99, "buy_box_is_fba": False, "lowest_fba": 47.50, "lowest_fbm": 42.99,
        "rank": 203, "sellers": 22, "fba_sellers": 8, "fbm_sellers": 14,
        "avg_90d": 46.00, "avg_fba_90d": 48.00, "rank_drops_90d": 290,
    },
    "673419357142": {
        "asin": "B09YN2GWJP",
        "title": "LEGO Marvel Spider-Man Final Battle 76261",
        "image": "https://m.media-amazon.com/images/I/81xCNM5FZOL._AC_SL1500_.jpg",
        "buy_box": 299.99, "buy_box_is_fba": True, "lowest_fba": 299.99, "lowest_fbm": 285.00,
        "rank": 456, "sellers": 18, "fba_sellers": 6, "fbm_sellers": 12,
        "avg_90d": 295.00, "avg_fba_90d": 298.00, "rank_drops_90d": 85,
    },
    "673419386654": {
        "asin": "B0BV6FMMWJ",
        "title": "LEGO City Express Passenger Train 60337",
        "image": "https://m.media-amazon.com/images/I/81Jt-MN8HYL._AC_SL1500_.jpg",
        # No active Buy Box — triggers Rule 3 (use historical)
        "buy_box": 0, "buy_box_is_fba": None, "lowest_fba": 185.00, "lowest_fbm": 175.00,
        "rank": 312, "sellers": 15, "fba_sellers": 4, "fbm_sellers": 11,
        "avg_90d": 182.50, "avg_fba_90d": 186.00, "rank_drops_90d": 45,
    },
    "673419340533": {
        "asin": "B09FM9FKK7",
        "title": "LEGO Harry Potter Hogwarts Castle 76419",
        "image": "https://m.media-amazon.com/images/I/91MaJB9u7gL._AC_SL1500_.jpg",
        "buy_box": 169.99, "buy_box_is_fba": True, "lowest_fba": 169.99, "lowest_fbm": 162.00,
        "rank": 178, "sellers": 42, "fba_sellers": 28, "fbm_sellers": 14,
        "avg_90d": 167.00, "avg_fba_90d": 168.50, "rank_drops_90d": 310,
    },
    "673419393829": {
        "asin": "B0CN1GXHJ7",
        "title": "LEGO Creator Expert Modular Bookshop 10270",
        "image": "https://m.media-amazon.com/images/I/91sBFYzFKHL._AC_SL1500_.jpg",
        # FBM has Buy Box
        "buy_box": 189.99, "buy_box_is_fba": False, "lowest_fba": 199.99, "lowest_fbm": 189.99,
        "rank": 267, "sellers": 20, "fba_sellers": 5, "fbm_sellers": 15,
        "avg_90d": 195.00, "avg_fba_90d": 198.00, "rank_drops_90d": 120,
    },
    "673419358491": {
        "asin": "B0B6G4VLMD",
        "title": "LEGO Architecture Great Pyramid of Giza 21058",
        "image": "https://m.media-amazon.com/images/I/71yHC4qT+wL._AC_SL1500_.jpg",
        "buy_box": 129.99, "buy_box_is_fba": True, "lowest_fba": 129.99, "lowest_fbm": 119.99,
        "rank": 334, "sellers": 25, "fba_sellers": 15, "fbm_sellers": 10,
        "avg_90d": 127.00, "avg_fba_90d": 128.50, "rank_drops_90d": 180,
    },
    "673419389211": {
        "asin": "B0BV6J9TW4",
        "title": "LEGO Speed Champions Porsche 963 76916",
        "image": "https://m.media-amazon.com/images/I/71b-VexrGRL._AC_SL1500_.jpg",
        "buy_box": 29.99, "buy_box_is_fba": True, "lowest_fba": 29.99, "lowest_fbm": 24.99,
        "rank": 45, "sellers": 48, "fba_sellers": 32, "fbm_sellers": 16,
        "avg_90d": 28.50, "avg_fba_90d": 29.00, "rank_drops_90d": 950,
    },
    "673419375412": {
        "asin": "B0BG2RM3FL",
        "title": "LEGO Botanicals Dried Flower Centerpiece 10314",
        "image": "https://m.media-amazon.com/images/I/81FOhFJRMfL._AC_SL1500_.jpg",
        # No Buy Box
        "buy_box": 0, "buy_box_is_fba": None, "lowest_fba": 52.00, "lowest_fbm": 44.99,
        "rank": 156, "sellers": 30, "fba_sellers": 10, "fbm_sellers": 20,
        "avg_90d": 48.00, "avg_fba_90d": 50.50, "rank_drops_90d": 340,
    },
    "673419393201": {
        "asin": "B0CN1MPKZ4",
        "title": "LEGO Ideas Vincent van Gogh Starry Night 21333",
        "image": "https://m.media-amazon.com/images/I/81DpIDJpqAL._AC_SL1500_.jpg",
        "buy_box": 169.99, "buy_box_is_fba": True, "lowest_fba": 169.99, "lowest_fbm": 159.99,
        "rank": 198, "sellers": 32, "fba_sellers": 20, "fbm_sellers": 12,
        "avg_90d": 165.00, "avg_fba_90d": 167.00, "rank_drops_90d": 250,
    },
    "673419356008": {
        "asin": "B09WL3CWFN",
        "title": "LEGO Friends Heartlake City Hospital 42621",
        "image": "https://m.media-amazon.com/images/I/81zBgpNgUqL._AC_SL1500_.jpg",
        "buy_box": 99.99, "buy_box_is_fba": True, "lowest_fba": 99.99, "lowest_fbm": 89.99,
        "rank": 389, "sellers": 19, "fba_sellers": 12, "fbm_sellers": 7,
        "avg_90d": 96.00, "avg_fba_90d": 98.00, "rank_drops_90d": 155,
    },
}

EXISTING_INVENTORY = [
    {"asin": "B0BV6HP8VM", "sku": "LEGO-10311", "price": 47.99, "qty": 5},
    {"asin": "B09FM9FKK7", "sku": "LEGO-76419", "price": 164.99, "qty": 2},
    {"asin": "B0CN1MPKZ4", "sku": "LEGO-21333", "price": 162.99, "qty": 3},
]


class MockAmazonAPI:
    """Mock API that returns realistic LEGO data for demos."""

    def lookup_by_upc(self, upc):
        if upc in LEGO_CATALOG:
            item = LEGO_CATALOG[upc]
            return {
                "asin": item["asin"],
                "title": item["title"],
                "image": item["image"],
            }

        h = int(hashlib.md5(upc.encode()).hexdigest()[:8], 16)
        random.seed(h)

        if random.random() < 0.3:
            return None

        set_num = 10000 + (h % 90000)
        themes = ["City", "Creator", "Technic", "Friends", "Star Wars", "Marvel", "Ninjago", "Architecture"]
        theme = themes[h % len(themes)]

        return {
            "asin": f"B0{''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=8))}",
            "title": f"LEGO {theme} Building Set {set_num}",
            "image": "",
        }

    def get_pricing(self, asin):
        for item in LEGO_CATALOG.values():
            if item["asin"] == asin:
                buy_box = item["buy_box"]
                return {
                    "buy_box_price": buy_box,
                    "lowest_price": item.get("lowest_fbm", buy_box * 0.9) if buy_box else item.get("lowest_fbm", 0),
                    "fba_fee": round((buy_box or item["avg_90d"]) * 0.12, 2),
                    "referral_fee": round((buy_box or item["avg_90d"]) * 0.15, 2),
                    "num_sellers": item["sellers"],
                    "sales_rank": item["rank"],
                }

        h = int(hashlib.md5(asin.encode()).hexdigest()[:8], 16)
        random.seed(h)
        buy_box = round(random.uniform(19.99, 299.99), 2)
        return {
            "buy_box_price": buy_box,
            "lowest_price": round(buy_box * random.uniform(0.85, 0.98), 2),
            "fba_fee": round(buy_box * 0.12, 2),
            "referral_fee": round(buy_box * 0.15, 2),
            "num_sellers": random.randint(5, 50),
            "sales_rank": random.randint(50, 5000),
        }

    def get_my_inventory(self):
        return EXISTING_INVENTORY

    def add_to_inventory(self, items):
        results = []
        for item in items:
            results.append({
                "asin": item["asin"],
                "status": "success",
                "message": f"Added {item.get('title', item['asin'])} to inventory",
                "sku": item.get("sku", f"AUTO-{item['asin'][-6:]}"),
            })
        return results


class MockKeepaAPI:
    """Mock Keepa data for demos."""

    def get_product(self, asin):
        for item in LEGO_CATALOG.values():
            if item["asin"] == asin:
                return {
                    "has_buy_box": item["buy_box"] > 0,
                    "buy_box_current": item["buy_box"],
                    "buy_box_avg_90d": item["avg_90d"],
                    "buy_box_is_fba": item["buy_box_is_fba"],
                    "lowest_fba_price": item["lowest_fba"],
                    "lowest_fba_avg_90d": item["avg_fba_90d"],
                    "lowest_fbm_price": item["lowest_fbm"],
                    "sales_rank_current": item["rank"],
                    "sales_rank_avg_90d": int(item["rank"] * 1.1),
                    "sales_rank_drops_90d": item["rank_drops_90d"],
                    "est_monthly_sales": item["rank_drops_90d"],
                }

        # Generate plausible data for unknown ASINs
        h = int(hashlib.md5(asin.encode()).hexdigest()[:8], 16)
        random.seed(h)
        buy_box = round(random.uniform(19.99, 299.99), 2)
        is_fba = random.random() > 0.25
        has_bb = random.random() > 0.15
        lowest_fba = round(buy_box * random.uniform(0.95, 1.05), 2) if is_fba else round(buy_box * random.uniform(1.02, 1.15), 2)

        return {
            "has_buy_box": has_bb,
            "buy_box_current": buy_box if has_bb else 0,
            "buy_box_avg_90d": round(buy_box * random.uniform(0.92, 1.05), 2),
            "buy_box_is_fba": is_fba if has_bb else None,
            "lowest_fba_price": lowest_fba,
            "lowest_fba_avg_90d": round(lowest_fba * random.uniform(0.95, 1.03), 2),
            "lowest_fbm_price": round(buy_box * random.uniform(0.8, 0.95), 2),
            "sales_rank_current": random.randint(50, 5000),
            "sales_rank_avg_90d": random.randint(60, 5500),
            "sales_rank_drops_90d": random.randint(20, 800),
            "est_monthly_sales": random.randint(20, 800),
        }

    def get_products_bulk(self, asins):
        return {asin: self.get_product(asin) for asin in asins}


class MockSellerAmpAPI:
    """Mock SellerAmp data for demos."""

    def analyze_product(self, asin, cost=0):
        for item in LEGO_CATALOG.values():
            if item["asin"] == asin:
                return {
                    "buy_box_price": item["buy_box"],
                    "buy_box_is_fba": item["buy_box_is_fba"],
                    "buy_box_seller": "Amazon FBA Seller" if item["buy_box_is_fba"] else ("Third Party Merchant" if item["buy_box_is_fba"] is False else ""),
                    "has_buy_box": item["buy_box"] > 0,
                    "lowest_fba_price": item["lowest_fba"],
                    "lowest_fba_seller": "TopBricks FBA",
                    "lowest_fbm_price": item["lowest_fbm"],
                    "lowest_fbm_seller": "BrickDeals Direct",
                    "fba_offer_count": item["fba_sellers"],
                    "fbm_offer_count": item["fbm_sellers"],
                    "total_offer_count": item["sellers"],
                    "is_hazmat": False,
                    "is_ip_complaint": asin == "B09YN2GWJP",  # Flag one for demo
                    "is_restricted": False,
                    "category": "Toys & Games",
                    "sales_rank": item["rank"],
                }

        h = int(hashlib.md5(asin.encode()).hexdigest()[:8], 16)
        random.seed(h)
        buy_box = round(random.uniform(19.99, 299.99), 2)
        is_fba = random.random() > 0.25
        has_bb = random.random() > 0.15
        fba_count = random.randint(2, 25)
        fbm_count = random.randint(1, 15)

        return {
            "buy_box_price": buy_box if has_bb else 0,
            "buy_box_is_fba": is_fba if has_bb else None,
            "buy_box_seller": "FBA Seller" if is_fba else "FBM Merchant",
            "has_buy_box": has_bb,
            "lowest_fba_price": round(buy_box * random.uniform(0.95, 1.08), 2),
            "lowest_fba_seller": "BestPriceFBA",
            "lowest_fbm_price": round(buy_box * random.uniform(0.80, 0.95), 2),
            "lowest_fbm_seller": "DirectSeller",
            "fba_offer_count": fba_count,
            "fbm_offer_count": fbm_count,
            "total_offer_count": fba_count + fbm_count,
            "is_hazmat": random.random() < 0.03,
            "is_ip_complaint": random.random() < 0.05,
            "is_restricted": random.random() < 0.02,
            "category": "Toys & Games",
            "sales_rank": random.randint(50, 5000),
        }
