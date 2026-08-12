"""Generate a repeatable dummy ecommerce catalog of 5,500+ products."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "products.csv"

CATEGORIES = {
    "Running Shoes": {
        "brands": ["Nike", "Adidas", "Puma", "Asics", "New Balance", "Reebok"],
        "nouns": ["Runner", "Sprint Shoe", "Trail Shoe", "Marathon Trainer"],
        "uses": ["morning running", "road running", "trail running"],
        "tags": ["shoes", "running", "sport", "footwear"],
    },
    "Casual Shoes": {
        "brands": ["Nike", "Adidas", "Puma", "Skechers", "Clarks"],
        "nouns": ["Sneaker", "Canvas Shoe", "Slip-On"],
        "uses": ["everyday wear", "walking"],
        "tags": ["shoes", "casual", "footwear"],
    },
    "Smartphones": {
        "brands": ["Samsung", "Apple", "Xiaomi", "OnePlus", "Google", "Motorola"],
        "nouns": ["Phone", "Smartphone", "5G Handset"],
        "uses": ["calling", "mobile photography", "apps"],
        "tags": ["phone", "mobile", "electronics"],
    },
    "Wireless Headphones": {
        "brands": ["Sony", "Bose", "JBL", "Sennheiser", "Apple", "Boat"],
        "nouns": ["Wireless Headphone", "Over-Ear Headphone", "ANC Headset"],
        "uses": ["listening to music", "calls", "commute"],
        "tags": ["headphones", "wireless", "audio", "music"],
    },
    "Earbuds": {
        "brands": ["Sony", "Samsung", "Apple", "JBL", "Boat", "Nothing"],
        "nouns": ["True Wireless Earbud", "In-Ear Bud"],
        "uses": ["listening to music", "workouts"],
        "tags": ["earbuds", "wireless", "audio"],
    },
    "Bluetooth Speakers": {
        "brands": ["JBL", "Sony", "Bose", "Marshall", "Anker"],
        "nouns": ["Bluetooth Speaker", "Portable Speaker"],
        "uses": ["listening to music", "parties", "outdoor audio"],
        "tags": ["speaker", "bluetooth", "audio", "music"],
    },
    "Laptop Bags": {
        "brands": ["Samsonite", "American Tourister", "Wildcraft", "Targus", "HP"],
        "nouns": ["Laptop Bag", "Laptop Backpack", "Messenger Bag"],
        "uses": ["carry a laptop", "office commute", "travel"],
        "tags": ["bag", "laptop", "travel", "office"],
    },
    "Backpacks": {
        "brands": ["Wildcraft", "Nike", "Adidas", "American Tourister", "Decathlon"],
        "nouns": ["Backpack", "Daypack", "Hiking Pack"],
        "uses": ["carry books", "travel", "hiking"],
        "tags": ["bag", "backpack", "travel"],
    },
    "Laptops": {
        "brands": ["Dell", "HP", "Lenovo", "Apple", "Asus", "Acer"],
        "nouns": ["Laptop", "Notebook", "Ultrabook"],
        "uses": ["work", "study", "programming"],
        "tags": ["laptop", "computer", "electronics"],
    },
    "Smartwatches": {
        "brands": ["Apple", "Samsung", "Garmin", "Fitbit", "Amazfit"],
        "nouns": ["Smartwatch", "Fitness Watch"],
        "uses": ["fitness tracking", "notifications"],
        "tags": ["watch", "wearable", "fitness"],
    },
    "Keyboards": {
        "brands": ["Logitech", "Keychron", "Razer", "Dell", "HP"],
        "nouns": ["Mechanical Keyboard", "Wireless Keyboard"],
        "uses": ["typing", "gaming", "office work"],
        "tags": ["keyboard", "computer", "accessory"],
    },
    "Computer Mice": {
        "brands": ["Logitech", "Razer", "HP", "Dell"],
        "nouns": ["Wireless Mouse", "Gaming Mouse"],
        "uses": ["computer control", "gaming"],
        "tags": ["mouse", "computer", "accessory"],
    },
    "Water Bottles": {
        "brands": ["Milton", "Cello", "Hydro Flask", "Decathlon"],
        "nouns": ["Insulated Bottle", "Sports Bottle"],
        "uses": ["carry water", "gym", "hiking"],
        "tags": ["bottle", "hydration", "sports"],
    },
    "Coffee Makers": {
        "brands": ["Nescafe", "Philips", "Breville", "DeLonghi"],
        "nouns": ["Coffee Maker", "Espresso Machine", "Drip Brewer"],
        "uses": ["make coffee", "kitchen"],
        "tags": ["coffee", "kitchen", "appliance"],
    },
    "Yoga Mats": {
        "brands": ["Decathlon", "Reebok", "Adidas", "Strauss"],
        "nouns": ["Yoga Mat", "Exercise Mat"],
        "uses": ["yoga", "home workout", "stretching"],
        "tags": ["yoga", "fitness", "mat"],
    },
}

ADJECTIVES = [
    "Pro", "Lite", "Max", "Air", "Ultra", "Plus", "Neo", "Prime", "Edge", "Core",
    "Sport", "Urban", "Classic", "Flex", "Pulse", "Nova", "Aero", "Swift",
]
COLORS = [
    "Black", "White", "Blue", "Red", "Grey", "Green", "Navy", "Silver", "Gold", "Orange",
]
SIZES = ["S", "M", "L", "XL", "16GB", "32GB", "64GB", "128GB", "256GB", "13in", "15in"]


def stable_price(sku: str, low: int, high: int) -> float:
    digest = hashlib.md5(sku.encode("utf-8")).hexdigest()
    value = int(digest[:8], 16)
    return round(low + (value % ((high - low) * 100)) / 100, 2)


def generate_rows(target: int = 5500) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    index = 1
    categories = list(CATEGORIES.items())
    while len(rows) < target:
        category, meta = categories[(index - 1) % len(categories)]
        brand = meta["brands"][(index - 1) % len(meta["brands"])]
        noun = meta["nouns"][(index - 1) % len(meta["nouns"])]
        adjective = ADJECTIVES[(index - 1) % len(ADJECTIVES)]
        color = COLORS[(index - 1) % len(COLORS)]
        size = SIZES[(index - 1) % len(SIZES)]
        use = meta["uses"][(index - 1) % len(meta["uses"])]
        sku = f"PRD-{index:05d}"
        name = f"{brand} {adjective} {noun} {color} {size}"
        description = (
            f"{name} is designed for {use}. "
            f"This {category.lower()} from {brand} is suitable for daily use, "
            f"travel, and gifting. Lightweight build with durable materials."
        )
        tags = "|".join(sorted(set(meta["tags"] + [brand.lower(), color.lower(), adjective.lower(), use.split()[0]])))
        image_slug = category.lower().replace(" ", "-")
        rows.append(
            {
                "sku": sku,
                "name": name,
                "description": description,
                "brand": brand,
                "category": category,
                "tags": tags,
                "price": f"{stable_price(sku, 12, 1499):.2f}",
                "image_url": f"/placeholders/{image_slug}.svg",
            }
        )
        index += 1
    return rows


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rows = generate_rows()
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["sku", "name", "description", "brand", "category", "tags", "price", "image_url"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} products to {OUTPUT}")


if __name__ == "__main__":
    main()
