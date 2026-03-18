"""Generate Amazon Seller Central flat file for bulk upload."""
import csv
import io


def generate_flat_file_csv(items):
    """Generate a flat file CSV string for Seller Central bulk upload."""
    output = io.StringIO()
    writer = csv.writer(output, delimiter="\t")

    # Amazon flat file headers for Toys & Games
    headers = [
        "sku", "product-id", "product-id-type", "price", "minimum-seller-allowed-price",
        "maximum-seller-allowed-price", "item-condition", "quantity", "add-delete",
        "will-ship-internationally", "expedited-shipping", "item-note",
        "fulfillment-center-id",
    ]
    writer.writerow(headers)

    for item in items:
        asin = item.get("asin", "")
        sku = item.get("sku", f"AUTO-{asin[-6:]}")
        price = item.get("price", item.get("buy_box_price", 0))
        qty = item.get("qty", 1)

        writer.writerow([
            sku,
            asin,
            "1",  # 1 = ASIN
            f"{price:.2f}",
            "",  # min price
            "",  # max price
            "11",  # 11 = New
            str(qty),
            "a",  # a = add
            "",  # international shipping
            "",  # expedited
            "",  # note
            "",  # fulfillment center (blank = MFN, AMAZON_NA for FBA)
        ])

    return output.getvalue()
