"""Mock Amazon API for demo/presentation mode.

Returns realistic LEGO set data so the app looks functional
before SP-API credentials are set up.
"""
import random
import hashlib


# Real LEGO sets with realistic pricing data
LEGO_CATALOG = {
    "673419388924": {
        "asin": "B0BV6HP8VM",
        "title": "LEGO Icons Orchid 10311 Building Set for Adults",
        "image": "https://m.media-amazon.com/images/I/81mL+AJ2SmL._AC_SL1500_.jpg",
        "buy_box": 49.99, "lowest": 44.99, "rank": 142, "sellers": 28,
    },
    "673419375818": {
        "asin": "B0BKR9C3Q4",
        "title": "LEGO Star Wars Millennium Falcon 75375",
        "image": "https://m.media-amazon.com/images/I/81xb-sIzSQL._AC_SL1500_.jpg",
        "buy_box": 84.99, "lowest": 79.99, "rank": 87, "sellers": 35,
    },
    "673419390095": {
        "asin": "B0C1J3YFGN",
        "title": "LEGO Technic Bugatti Bolide 42151",
        "image": "https://m.media-amazon.com/images/I/71Gs+MOkRaL._AC_SL1500_.jpg",
        "buy_box": 49.99, "lowest": 42.99, "rank": 203, "sellers": 22,
    },
    "673419357142": {
        "asin": "B09YN2GWJP",
        "title": "LEGO Marvel Spider-Man Final Battle 76261",
        "image": "https://m.media-amazon.com/images/I/81xCNM5FZOL._AC_SL1500_.jpg",
        "buy_box": 299.99, "lowest": 289.99, "rank": 456, "sellers": 18,
    },
    "673419386654": {
        "asin": "B0BV6FMMWJ",
        "title": "LEGO City Express Passenger Train 60337",
        "image": "https://m.media-amazon.com/images/I/81Jt-MN8HYL._AC_SL1500_.jpg",
        "buy_box": 189.99, "lowest": 179.99, "rank": 312, "sellers": 15,
    },
    "673419340533": {
        "asin": "B09FM9FKK7",
        "title": "LEGO Harry Potter Hogwarts Castle 76419",
        "image": "https://m.media-amazon.com/images/I/91MaJB9u7gL._AC_SL1500_.jpg",
        "buy_box": 169.99, "lowest": 159.99, "rank": 178, "sellers": 42,
    },
    "673419393829": {
        "asin": "B0CN1GXHJ7",
        "title": "LEGO Creator Expert Modular Bookshop 10270",
        "image": "https://m.media-amazon.com/images/I/91sBFYzFKHL._AC_SL1500_.jpg",
        "buy_box": 199.99, "lowest": 189.99, "rank": 267, "sellers": 20,
    },
    "673419358491": {
        "asin": "B0B6G4VLMD",
        "title": "LEGO Architecture Great Pyramid of Giza 21058",
        "image": "https://m.media-amazon.com/images/I/71yHC4qT+wL._AC_SL1500_.jpg",
        "buy_box": 129.99, "lowest": 119.99, "rank": 334, "sellers": 25,
    },
    "673419389211": {
        "asin": "B0BV6J9TW4",
        "title": "LEGO Speed Champions Porsche 963 76916",
        "image": "https://m.media-amazon.com/images/I/71b-VexrGRL._AC_SL1500_.jpg",
        "buy_box": 29.99, "lowest": 24.99, "rank": 45, "sellers": 48,
    },
    "673419375412": {
        "asin": "B0BG2RM3FL",
        "title": "LEGO Botanicals Dried Flower Centerpiece 10314",
        "image": "https://m.media-amazon.com/images/I/81FOhFJRMfL._AC_SL1500_.jpg",
        "buy_box": 49.99, "lowest": 44.99, "rank": 156, "sellers": 30,
    },
    "673419393201": {
        "asin": "B0CN1MPKZ4",
        "title": "LEGO Ideas Vincent van Gogh Starry Night 21333",
        "image": "https://m.media-amazon.com/images/I/81DpIDJpqAL._AC_SL1500_.jpg",
        "buy_box": 169.99, "lowest": 159.99, "rank": 198, "sellers": 32,
    },
    "673419356008": {
        "asin": "B09WL3CWFN",
        "title": "LEGO Friends Heartlake City Hospital 42621",
        "image": "https://m.media-amazon.com/images/I/81zBgpNgUqL._AC_SL1500_.jpg",
        "buy_box": 99.99, "lowest": 89.99, "rank": 389, "sellers": 19,
    },
}

# Existing inventory (mock - items the seller already has listed)
EXISTING_INVENTORY = [
    {"asin": "B0BV6HP8VM", "sku": "LEGO-10311", "price": 47.99, "qty": 5},
    {"asin": "B09FM9FKK7", "sku": "LEGO-76419", "price": 164.99, "qty": 2},
    {"asin": "B0CN1MPKZ4", "sku": "LEGO-21333", "price": 162.99, "qty": 3},
]


class MockAmazonAPI:
    """Mock API that returns realistic LEGO data for demos."""

    def lookup_by_upc(self, upc):
        """Look up an ASIN by UPC code."""
        if upc in LEGO_CATALOG:
            item = LEGO_CATALOG[upc]
            return {
                "asin": item["asin"],
                "title": item["title"],
                "image": item["image"],
            }

        # For unknown UPCs, generate plausible data based on the UPC hash
        # This way the same UPC always returns the same mock data
        h = int(hashlib.md5(upc.encode()).hexdigest()[:8], 16)
        random.seed(h)

        # 70% chance of finding a match for unknown UPCs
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
        """Get pricing data for an ASIN."""
        # Check if it's a known catalog item
        for item in LEGO_CATALOG.values():
            if item["asin"] == asin:
                return {
                    "buy_box_price": item["buy_box"],
                    "lowest_price": item["lowest"],
                    "fba_fee": round(item["buy_box"] * 0.12, 2),  # ~12% FBA fee
                    "referral_fee": round(item["buy_box"] * 0.15, 2),  # 15% referral
                    "num_sellers": item["sellers"],
                    "sales_rank": item["rank"],
                }

        # Generate plausible pricing for unknown ASINs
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
        """Get current seller inventory."""
        return EXISTING_INVENTORY

    def add_to_inventory(self, items):
        """Mock adding items to inventory."""
        results = []
        for item in items:
            results.append({
                "asin": item["asin"],
                "status": "success",
                "message": f"Added {item.get('title', item['asin'])} to inventory",
                "sku": item.get("sku", f"AUTO-{item['asin'][-6:]}"),
            })
        return results
