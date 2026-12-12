import logging
from decimal import Decimal
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.security import hash_password
from app.core.constants import ProductStatus, ProductCondition
from app.database.models.users import User, UserProfile
from app.database.models.products import Category, Product, ProductImage
from app.services.product_service import seed_categories_if_empty

logger = logging.getLogger("dealbridge.seed")

DEMO_SELLERS = [
    {
        "email": "techworld@dealbridge.ai",
        "full_name": "TechWorld Official Store",
        "city": "Karachi",
        "phone": "+92 300 1122334",
        "bio": "Authorized reseller of premium consumer electronics, flagships, and accessories."
    },
    {
        "email": "digitalhub@dealbridge.ai",
        "full_name": "Digital Hub Electronics",
        "city": "Lahore",
        "phone": "+92 321 4455667",
        "bio": "Specializing in enterprise workstations, ultrabooks, tablets, and monitors."
    },
    {
        "email": "fashionhouse@dealbridge.ai",
        "full_name": "Fashion House Studio",
        "city": "Karachi",
        "phone": "+92 333 7788990",
        "bio": "Curated modern apparel, footwear, luxury leather goods, and timeless watches."
    },
    {
        "email": "homestyle@dealbridge.ai",
        "full_name": "HomeStyle Living & Decor",
        "city": "Islamabad",
        "phone": "+92 345 9900112",
        "bio": "Ergonomic furniture, smart home appliances, and contemporary office equipment."
    },
    {
        "email": "sportspro@dealbridge.ai",
        "full_name": "SportsPro Gear & Fitness",
        "city": "Lahore",
        "phone": "+92 312 2233445",
        "bio": "Professional fitness gear, gym hardware, athletic footwear, and activewear."
    },
    {
        "email": "autogear@dealbridge.ai",
        "full_name": "AutoGear Pro Accessories",
        "city": "Rawalpindi",
        "phone": "+92 301 5566778",
        "bio": "Automotive electronics, LED lighting systems, dashcams, and car care tools."
    },
    {
        "email": "beautystore@dealbridge.ai",
        "full_name": "Glow & Care Beauty Store",
        "city": "Karachi",
        "phone": "+92 334 6677889",
        "bio": "Authentic luxury perfumes, clinical skincare formulas, and premium styling tech."
    },
    {
        "email": "gamezone@dealbridge.ai",
        "full_name": "GameZone Gaming & VR",
        "city": "Islamabad",
        "phone": "+92 315 8899001",
        "bio": "Next-gen consoles, VR systems, gaming peripherals, and enthusiast gear."
    }
]

# (sku, title, category_slug, seller_email, brand, model, price, private_min, stock, condition, warranty, location, delivery, desc, image_url)
DEMO_PRODUCTS = [
    # 1. Smartphones
    (
        "DEMO-SMART-001",
        "Apple iPhone 15 Pro Max 256GB Natural Titanium",
        "smartphones",
        "techworld@dealbridge.ai",
        "Apple",
        "iPhone 15 Pro Max",
        Decimal("345000.00"),
        Decimal("330000.00"),
        8,
        "new",
        "Official 1-Year Apple Warranty",
        "Karachi",
        "Insured Same-Day Courier",
        "Brand new sealed factory box pack. A17 Pro chip, aerospace titanium frame, 48MP main camera with 5x optical zoom.",
        "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-SMART-002",
        "Samsung Galaxy S24 Ultra 512GB Titanium Black",
        "smartphones",
        "techworld@dealbridge.ai",
        "Samsung",
        "Galaxy S24 Ultra",
        Decimal("310000.00"),
        Decimal("295000.00"),
        6,
        "new",
        "Official 1-Year Samsung Warranty",
        "Lahore",
        "Standard Courier 1-2 Days",
        "Snapdragon 8 Gen 3 for Galaxy, Galaxy AI features, built-in S-Pen, 200MP quad camera setup, flat 120Hz AMOLED display.",
        "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-SMART-003",
        "Google Pixel 8 Pro 128GB Obsidian",
        "smartphones",
        "techworld@dealbridge.ai",
        "Google",
        "Pixel 8 Pro",
        Decimal("185000.00"),
        Decimal("175000.00"),
        4,
        "new",
        "International 1-Year Warranty",
        "Islamabad",
        "Express Air Courier",
        "Google Tensor G3 processor, industry-leading AI computational photography, temperature sensor, Super Actua display.",
        "https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=600&auto=format&fit=crop"
    ),

    # 2. Laptops
    (
        "DEMO-LAP-001",
        "Dell XPS 15 9530 Intel Core i9 32GB RAM 1TB SSD",
        "laptops",
        "digitalhub@dealbridge.ai",
        "Dell",
        "XPS 15 9530",
        Decimal("485000.00"),
        Decimal("470000.00"),
        5,
        "new",
        "International 1-Year Warranty",
        "Lahore",
        "Insured Express Delivery",
        "Intel Core i9-13900H, NVIDIA GeForce RTX 4070 8GB, 3.5K OLED touchscreen, CNC machined aluminum chassis.",
        "https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-LAP-002",
        "Apple MacBook Pro 16-inch M3 Pro 18GB 512GB Space Black",
        "laptops",
        "digitalhub@dealbridge.ai",
        "Apple",
        "MacBook Pro 16 M3",
        Decimal("520000.00"),
        Decimal("505000.00"),
        4,
        "new",
        "Apple Official 1-Year Warranty",
        "Karachi",
        "Same-Day Courier Delivery",
        "Apple M3 Pro 12-core CPU, 18-core GPU, Liquid Retina XDR display, up to 22 hours battery life, MagSafe 3 charging.",
        "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-LAP-003",
        "Lenovo ThinkPad X1 Carbon Gen 11 Core i7 16GB 512GB",
        "laptops",
        "digitalhub@dealbridge.ai",
        "Lenovo",
        "ThinkPad X1 Carbon",
        Decimal("340000.00"),
        Decimal("325000.00"),
        7,
        "new",
        "3-Year Onsite Premier Support",
        "Islamabad",
        "Standard Courier 2-3 Days",
        "Ultralight carbon-fiber business notebook, Intel Core i7-1365U vPro, legendary ThinkPad keyboard, 14-inch WUXGA display.",
        "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=600&auto=format&fit=crop"
    ),

    # 3. Tablets
    (
        "DEMO-TAB-001",
        "Apple iPad Air 11-inch M2 Chip 128GB Wi-Fi Space Gray",
        "tablets",
        "digitalhub@dealbridge.ai",
        "Apple",
        "iPad Air M2",
        Decimal("175000.00"),
        Decimal("168000.00"),
        10,
        "new",
        "Official 1-Year Apple Warranty",
        "Karachi",
        "Standard Courier",
        "Apple M2 chip, Liquid Retina display with P3 wide color, landscape 12MP front camera with Center Stage, Apple Pencil Pro ready.",
        "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-TAB-002",
        "Samsung Galaxy Tab S9 Ultra 256GB with S-Pen",
        "tablets",
        "digitalhub@dealbridge.ai",
        "Samsung",
        "Galaxy Tab S9 Ultra",
        Decimal("225000.00"),
        Decimal("215000.00"),
        5,
        "new",
        "Official 1-Year Warranty",
        "Lahore",
        "Express Courier Delivery",
        "Massive 14.6-inch Dynamic AMOLED 2X 120Hz display, IP68 water & dust resistance, bundled ultra-low-latency S-Pen, quad speakers.",
        "https://images.unsplash.com/photo-1561154464-82e9adf32764?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-TAB-003",
        "Microsoft Surface Pro 9 Intel Core i5 16GB 256GB Platinum",
        "tablets",
        "digitalhub@dealbridge.ai",
        "Microsoft",
        "Surface Pro 9",
        Decimal("260000.00"),
        Decimal("245000.00"),
        3,
        "new",
        "1-Year Hardware Warranty",
        "Islamabad",
        "Air Express Courier",
        "2-in-1 versatile workstation tablet with built-in kickstand, 13-inch PixelSense Flow touchscreen, dual Thunderbolt 4 ports.",
        "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=600&auto=format&fit=crop"
    ),

    # 4. Gaming
    (
        "DEMO-GAME-001",
        "Sony PlayStation 5 Slim Digital Edition 1TB",
        "gaming",
        "gamezone@dealbridge.ai",
        "Sony",
        "PS5 Slim",
        Decimal("165000.00"),
        Decimal("158000.00"),
        12,
        "new",
        "6-Month Seller Warranty",
        "Islamabad",
        "Standard Courier 2-3 Days",
        "Latest slim chassis design, 1TB high-speed NVMe SSD storage, 4K ray-tracing gaming, 1 DualSense wireless haptic controller.",
        "https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-GAME-002",
        "Xbox Series X 1TB Gaming Console Carbon Black",
        "gaming",
        "gamezone@dealbridge.ai",
        "Microsoft",
        "Xbox Series X",
        Decimal("155000.00"),
        Decimal("148000.00"),
        8,
        "new",
        "1-Year Microsoft Warranty",
        "Karachi",
        "Courier Same-Day",
        "12 teraflops raw graphical processing power, DirectX Raytracing, Quick Resume for multiple games, 4K 120FPS gaming ready.",
        "https://images.unsplash.com/photo-1621259182978-fbf93132d53d?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-GAME-003",
        "Nintendo Switch OLED Model with White Joy-Con",
        "gaming",
        "gamezone@dealbridge.ai",
        "Nintendo",
        "Switch OLED",
        Decimal("88000.00"),
        Decimal("82000.00"),
        15,
        "new",
        "6-Month Seller Warranty",
        "Lahore",
        "Express Courier",
        "Vibrant 7-inch OLED screen, wide adjustable tabletop stand, 64GB internal storage, enhanced audio in handheld mode.",
        "https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=600&auto=format&fit=crop"
    ),

    # 5. Headphones
    (
        "DEMO-HEAD-001",
        "Sony WH-1000XM5 Wireless Noise-Cancelling Headphones Silver",
        "headphones",
        "techworld@dealbridge.ai",
        "Sony",
        "WH-1000XM5",
        Decimal("82000.00"),
        Decimal("78000.00"),
        15,
        "new",
        "1-Year Official Warranty",
        "Karachi",
        "Express Delivery",
        "Industry-leading active noise canceling with two processors and 8 microphones, 30 hours battery life, multipoint pairing.",
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-HEAD-002",
        "Apple AirPods Pro 2nd Gen with USB-C MagSafe Case",
        "headphones",
        "techworld@dealbridge.ai",
        "Apple",
        "AirPods Pro 2",
        Decimal("62000.00"),
        Decimal("58000.00"),
        20,
        "new",
        "Official 1-Year Apple Warranty",
        "Lahore",
        "Courier Same-Day",
        "Apple H2 chip, 2x more Active Noise Cancellation, Adaptive Audio, Personalized Spatial Audio, USB-C charging case.",
        "https://images.unsplash.com/photo-1600294037681-c80b4cb5b434?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-HEAD-003",
        "Bose QuietComfort 45 Bluetooth Wireless Headphones Black",
        "headphones",
        "techworld@dealbridge.ai",
        "Bose",
        "QC 45",
        Decimal("74000.00"),
        Decimal("70000.00"),
        9,
        "new",
        "1-Year International Warranty",
        "Islamabad",
        "Standard Courier",
        "Iconic QuietComfort acoustic noise cancelling, Aware Mode, lightweight synthetic leather cushions, 24-hour battery reserve.",
        "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop"
    ),

    # 6. Smart Watches
    (
        "DEMO-WATCH-001",
        "Apple Watch Series 9 GPS 45mm Midnight Aluminum",
        "smart-watches",
        "techworld@dealbridge.ai",
        "Apple",
        "Watch Series 9",
        Decimal("115000.00"),
        Decimal("108000.00"),
        11,
        "new",
        "Apple 1-Year Warranty",
        "Karachi",
        "Express Delivery",
        "S9 SiP with double tap gesture control, 2000 nits Always-On Retina display, ECG and blood oxygen sensors, crash detection.",
        "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-WATCH-002",
        "Samsung Galaxy Watch 6 Classic 47mm Bluetooth Silver",
        "smart-watches",
        "techworld@dealbridge.ai",
        "Samsung",
        "Galaxy Watch 6 Classic",
        Decimal("72000.00"),
        Decimal("67000.00"),
        14,
        "new",
        "Samsung 1-Year Warranty",
        "Lahore",
        "Courier Delivery",
        "Rotating bezel navigation, sapphire crystal glass, advanced sleep coaching, BIA body composition analysis, Wear OS.",
        "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-WATCH-003",
        "Garmin Forerunner 265 GPS Running Smartwatch Black",
        "smart-watches",
        "sportspro@dealbridge.ai",
        "Garmin",
        "Forerunner 265",
        Decimal("135000.00"),
        Decimal("125000.00"),
        6,
        "new",
        "Garmin Official 1-Year",
        "Islamabad",
        "Insured Air Cargo",
        "Brilliant AMOLED touchscreen, training readiness score, multi-band GPS with SatIQ technology, up to 13 days battery life.",
        "https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=600&auto=format&fit=crop"
    ),

    # 7. Cameras
    (
        "DEMO-CAM-001",
        "Sony Alpha A7 IV Mirrorless Camera Body Only",
        "cameras",
        "digitalhub@dealbridge.ai",
        "Sony",
        "Alpha A7 IV",
        Decimal("580000.00"),
        Decimal("560000.00"),
        3,
        "new",
        "Official Sony 1-Year Warranty",
        "Karachi",
        "Insured Courier",
        "33MP full-frame Exmor R CMOS sensor, 4K 60p 10-bit 4:2:2 video, real-time eye AF for humans, animals, and birds, 5-axis IBIS.",
        "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-CAM-002",
        "Canon EOS R6 Mark II Mirrorless Camera with 24-105mm Lens",
        "cameras",
        "digitalhub@dealbridge.ai",
        "Canon",
        "EOS R6 Mark II",
        Decimal("690000.00"),
        Decimal("665000.00"),
        2,
        "new",
        "Canon Official 1-Year Warranty",
        "Lahore",
        "Insured Courier",
        "24.2MP full-frame CMOS sensor, up to 40 fps electronic shutter, 6K oversampled 4K 60p, dual pixel CMOS AF II with vehicle tracking.",
        "https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-CAM-003",
        "DJI Mini 4 Pro Fly More Combo Drone with RC 2 Controller",
        "cameras",
        "digitalhub@dealbridge.ai",
        "DJI",
        "Mini 4 Pro",
        Decimal("275000.00"),
        Decimal("260000.00"),
        5,
        "new",
        "DJI International 1-Year",
        "Islamabad",
        "Express Cargo",
        "Sub-249g ultra-compact drone, omnidirectional obstacle sensing, 4K/60fps HDR true vertical shooting, 20km FHD video transmission.",
        "https://images.unsplash.com/photo-1527977966376-1c8408f9f108?w=600&auto=format&fit=crop"
    ),

    # 8. Computer Accessories
    (
        "DEMO-COMP-001",
        "Logitech MX Master 3S Wireless Performance Mouse",
        "computer-accessories",
        "digitalhub@dealbridge.ai",
        "Logitech",
        "MX Master 3S",
        Decimal("26500.00"),
        Decimal("24000.00"),
        25,
        "new",
        "Logitech 1-Year Warranty",
        "Karachi",
        "Standard Courier",
        "8,000 DPI any-surface tracking with quiet clicks, MagSpeed electromagnetic scrolling up to 1,000 lines per second, USB-C quick charge.",
        "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-COMP-002",
        "Keychron Q1 Pro Wireless Custom Mechanical Keyboard RGB",
        "computer-accessories",
        "digitalhub@dealbridge.ai",
        "Keychron",
        "Q1 Pro",
        Decimal("48000.00"),
        Decimal("44000.00"),
        12,
        "new",
        "1-Year Seller Warranty",
        "Lahore",
        "Courier Delivery",
        "Full CNC aluminum body, 75% layout, hot-swappable Keychron K Pro mechanical switches, QMK/VIA programmable, Mac & Windows support.",
        "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-COMP-003",
        "Anker 10-in-1 USB-C Docking Station Dual 4K HDMI",
        "computer-accessories",
        "digitalhub@dealbridge.ai",
        "Anker",
        "563 USB-C Hub",
        Decimal("32000.00"),
        Decimal("29000.00"),
        18,
        "new",
        "18-Month Anker Warranty",
        "Islamabad",
        "Standard Courier",
        "Dual 4K@60Hz display support, 100W Power Delivery pass-through, Gigabit Ethernet, 10Gbps high-speed USB-C & USB-A data ports.",
        "https://images.unsplash.com/photo-1544652478-6653e09f18a2?w=600&auto=format&fit=crop"
    ),

    # 9. Home Appliances
    (
        "DEMO-HOME-001",
        "DeLonghi Magnifica S Automatic Espresso Coffee Machine",
        "home-appliances",
        "homestyle@dealbridge.ai",
        "DeLonghi",
        "ECAM22.110.B",
        Decimal("145000.00"),
        Decimal("138000.00"),
        6,
        "new",
        "Official 2-Year Warranty",
        "Karachi",
        "Fragile Cargo Courier",
        "Bean-to-cup espresso and cappuccino machine with integrated steel burr grinder, manual milk frothing wand, 15 bar pump pressure.",
        "https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-HOME-002",
        "Dyson V12 Detect Slim Cordless Vacuum Cleaner Yellow/Nickel",
        "home-appliances",
        "homestyle@dealbridge.ai",
        "Dyson",
        "V12 Detect Slim",
        Decimal("195000.00"),
        Decimal("185000.00"),
        4,
        "new",
        "2-Year Dyson Official Warranty",
        "Lahore",
        "Insured Courier",
        "Laser reveals invisible dust on hard floors, piezo sensor sizes and counts particles, scientific proof of a deep clean, 60m runtime.",
        "https://images.unsplash.com/photo-1558317374-067fb5f30001?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-HOME-003",
        "Philips Airfryer XXL Smart Sensing Technology 7.3L",
        "home-appliances",
        "homestyle@dealbridge.ai",
        "Philips",
        "HD9860/90",
        Decimal("58000.00"),
        Decimal("53000.00"),
        14,
        "new",
        "2-Year Official Philips Warranty",
        "Islamabad",
        "Standard Delivery",
        "Smart Sensing technology automatically adjusts time and temperature during cooking, Twin TurboStar technology removes excess fat.",
        "https://images.unsplash.com/photo-1584269600464-37b1b58a9fe7?w=600&auto=format&fit=crop"
    ),

    # 10. Furniture
    (
        "DEMO-FURN-001",
        "Herman Miller Aeron Ergonomic Office Chair Graphite Size B",
        "furniture",
        "homestyle@dealbridge.ai",
        "Herman Miller",
        "Aeron",
        Decimal("320000.00"),
        Decimal("300000.00"),
        5,
        "new",
        "12-Year Herman Miller Warranty",
        "Karachi",
        "Heavy Freight Delivery",
        "Pellicle breathable mesh back and seat, PostureFit SL adjustable spinal support, fully adjustable armrests, forward tilt limiter.",
        "https://images.unsplash.com/photo-1580481077195-c3a936a44bf7?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-FURN-002",
        "Autonomous SmartDesk Pro Dual Motor Electric Standing Desk",
        "furniture",
        "homestyle@dealbridge.ai",
        "Autonomous",
        "SmartDesk Pro",
        Decimal("125000.00"),
        Decimal("118000.00"),
        8,
        "new",
        "5-Year Manufacturer Warranty",
        "Lahore",
        "Assembled Freight",
        "Heavy-duty dual motorized steel frame, 4 programmable height memory presets, solid wood desktop finish (53 x 29 inches).",
        "https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-FURN-003",
        "Modern Minimalist Solid Oak Wood Bookshelf 5-Tier",
        "furniture",
        "homestyle@dealbridge.ai",
        "HomeStyle",
        "Oak-5T",
        Decimal("42000.00"),
        Decimal("38000.00"),
        10,
        "new",
        "1-Year Structural Warranty",
        "Islamabad",
        "Standard Flatpack Delivery",
        "Handcrafted natural solid oak timber, scratch-resistant matte clear coating, reinforced anti-wobble triangular framing.",
        "https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=600&auto=format&fit=crop"
    ),

    # 11. Fashion
    (
        "DEMO-FASH-001",
        "Men's Premium Italian Wool Blend Blazer Slim Fit Navy",
        "fashion",
        "fashionhouse@dealbridge.ai",
        "Fashion House",
        "Navy Blazer 2026",
        Decimal("28000.00"),
        Decimal("25000.00"),
        20,
        "new",
        "Satisfaction Guarantee / Exchange",
        "Karachi",
        "Standard Courier",
        "Crafted from premium breathable wool blend fabric with satin lining, double-vented back, pick-stitched notch lapels.",
        "https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-FASH-002",
        "Women's Genuine Leather Crossbody Luxury Handbag Tan",
        "fashion",
        "fashionhouse@dealbridge.ai",
        "Artisan Leather",
        "Classic Tan",
        Decimal("35000.00"),
        Decimal("31000.00"),
        15,
        "new",
        "6-Month Leather Care Warranty",
        "Lahore",
        "Courier Delivery",
        "100% full-grain top layer cowhide leather, gold-tone brushed brass hardware, multi-compartment organizing interior.",
        "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-FASH-003",
        "Seiko 5 Sports Automatic Stainless Steel Watch Black Dial",
        "fashion",
        "fashionhouse@dealbridge.ai",
        "Seiko",
        "SRPD55K1",
        Decimal("68000.00"),
        Decimal("62000.00"),
        12,
        "new",
        "1-Year International Warranty",
        "Islamabad",
        "Insured Courier",
        "Caliber 4R36 automatic movement with manual winding capability, 41-hour power reserve, 100m water resistance, Lumibrite hands.",
        "https://images.unsplash.com/photo-1524805444758-089113d48a6d?w=600&auto=format&fit=crop"
    ),

    # 12. Beauty
    (
        "DEMO-BEAUTY-001",
        "Dyson Supersonic Hair Dryer Ceramic Pop Edition",
        "beauty",
        "beautystore@dealbridge.ai",
        "Dyson",
        "Supersonic HD07",
        Decimal("128000.00"),
        Decimal("120000.00"),
        7,
        "new",
        "2-Year Dyson Official Warranty",
        "Karachi",
        "Express Courier",
        "Intelligent heat control prevents extreme heat damage, V9 digital motor spins at up to 110,000rpm, includes 5 magnetic styling attachments.",
        "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-BEAUTY-002",
        "Estee Lauder Advanced Night Repair Synchronized Recovery Complex 50ml",
        "beauty",
        "beautystore@dealbridge.ai",
        "Estee Lauder",
        "ANR 50ml",
        Decimal("32000.00"),
        Decimal("29000.00"),
        25,
        "new",
        "100% Original Authenticity Guarantee",
        "Lahore",
        "Standard Delivery",
        "Deeply penetrating serum that harnesses Chronolux Power Signal Technology to reduce key signs of aging and boost radiance.",
        "https://images.unsplash.com/photo-1608248597359-58b997cce0ef?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-BEAUTY-003",
        "Chanel Bleu de Chanel Eau de Parfum for Men 100ml",
        "beauty",
        "beautystore@dealbridge.ai",
        "Chanel",
        "Bleu EDP",
        Decimal("46000.00"),
        Decimal("42000.00"),
        16,
        "new",
        "100% Original Sealed Box",
        "Islamabad",
        "Insured Courier",
        "Woody, aromatic fragrance with cedar notes and amber accord. Highly long-lasting projection and sophisticated sillage.",
        "https://images.unsplash.com/photo-1592945403244-b3fbafd7f539?w=600&auto=format&fit=crop"
    ),

    # 13. Sports
    (
        "DEMO-SPORT-001",
        "Bowflex SelectTech 552 Adjustable Dumbbells Pair",
        "sports",
        "sportspro@dealbridge.ai",
        "Bowflex",
        "SelectTech 552",
        Decimal("85000.00"),
        Decimal("79000.00"),
        9,
        "new",
        "2-Year Parts & Plates Warranty",
        "Lahore",
        "Heavy Freight",
        "Rapid turn-dial selector system adjusts from 5 to 52.5 lbs per dumbbell. Replaces 15 pairs of traditional weights in a compact footprint.",
        "https://images.unsplash.com/photo-1584735935682-2f2b69dff9d2?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-SPORT-002",
        "Nike Air Zoom Pegasus 40 Men's Road Running Shoes Black/White",
        "sports",
        "sportspro@dealbridge.ai",
        "Nike",
        "Pegasus 40",
        Decimal("34000.00"),
        Decimal("30000.00"),
        18,
        "new",
        "Authenticity & Fit Exchange",
        "Karachi",
        "Standard Courier",
        "Nike React foam cushioning with two Zoom Air units, engineered single-layer mesh upper, waffle-inspired rubber outsole traction.",
        "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-SPORT-003",
        "Manduka PRO Yoga and Pilates Mat 6mm Extra Thick Black",
        "sports",
        "sportspro@dealbridge.ai",
        "Manduka",
        "PRO 71",
        Decimal("26000.00"),
        Decimal("23000.00"),
        22,
        "new",
        "Lifetime Guarantee",
        "Islamabad",
        "Standard Courier",
        "Ultra-dense high-density PVC cushion protects joints, non-slip textured surface, OEKO-TEX certified non-toxic manufacturing.",
        "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=600&auto=format&fit=crop"
    ),

    # 14. Auto Accessories
    (
        "DEMO-AUTO-001",
        "70mai Dash Cam Omni 360 Full View Night Vision with 4G",
        "auto-accessories",
        "autogear@dealbridge.ai",
        "70mai",
        "Omni X200",
        Decimal("38000.00"),
        Decimal("34000.00"),
        14,
        "new",
        "1-Year 70mai Warranty",
        "Rawalpindi",
        "Standard Courier",
        "First 360-degree rotating design eliminates blind spots, AI motion detection for 24H parking monitoring, 1080p 60FPS PureCel Plus-S HDR.",
        "https://images.unsplash.com/photo-1558981806-ec527fa84c39?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-AUTO-002",
        "Baseus Portable Tire Inflator Air Compressor 150 PSI Rechargeable",
        "auto-accessories",
        "autogear@dealbridge.ai",
        "Baseus",
        "Energy Source Pro",
        Decimal("14500.00"),
        Decimal("12800.00"),
        30,
        "new",
        "6-Month Replacement Warranty",
        "Lahore",
        "Courier Delivery",
        "Cordless lithium-powered tire pump with digital pressure LCD readout, auto shutoff at preset PSI, built-in LED flashlight.",
        "https://images.unsplash.com/photo-1580273916550-e323be2ae537?w=600&auto=format&fit=crop"
    ),
    (
        "DEMO-AUTO-003",
        "Philips Ultinon Pro9100 LED H4 Headlight Bulbs Pair",
        "auto-accessories",
        "autogear@dealbridge.ai",
        "Philips",
        "Pro9100 H4",
        Decimal("27000.00"),
        Decimal("24500.00"),
        20,
        "new",
        "2-Year Official Philips Warranty",
        "Karachi",
        "Standard Courier",
        "Up to 350% brighter light on the road, Lumileds TopContact LEDs, 5800 Kelvin cool white light, AirBoost thermal management.",
        "https://images.unsplash.com/photo-1486006920555-c77dce18193b?w=600&auto=format&fit=crop"
    )
]

def seed_demo_sellers_if_empty(db: Session) -> Dict[str, User]:
    """
    Ensure demo seller accounts exist deterministically and idempotently.
    Returns mapping of email -> User object.
    """
    seller_map: Dict[str, User] = {}
    default_pw = hash_password("DealBridge123!")

    for item in DEMO_SELLERS:
        email = item["email"]
        seller = db.query(User).filter(User.email == email).first()
        if not seller:
            seller = User(
                email=email,
                hashed_password=default_pw,
                is_active=True,
                is_verified=True,
                is_admin=False,
                is_seller=True
            )
            db.add(seller)
            db.flush()
            profile = UserProfile(
                user_id=seller.id,
                full_name=item["full_name"],
                city=item["city"],
                phone=item["phone"],
                bio=item["bio"]
            )
            db.add(profile)
            db.flush()
            logger.info("Demo seller created: %s (%s)", item["full_name"], email)
        seller_map[email] = seller

    db.commit()
    return seller_map

def seed_demo_products_if_empty(db: Session) -> int:
    """
    Idempotent product seeding:
    - Checks whether each product already exists by SKU or exact Title.
    - Adds only missing products across the active categories.
    - Returns count of newly created demo products.
    """
    seed_categories_if_empty(db)
    sellers = seed_demo_sellers_if_empty(db)

    # Cache categories by slug
    categories_by_slug: Dict[str, Category] = {
        c.slug: c for c in db.query(Category).all()
    }

    added_count = 0
    fallback_seller = next(iter(sellers.values()))

    for prod_tuple in DEMO_PRODUCTS:
        (
            sku, title, cat_slug, seller_email, brand, model,
            price, private_min, stock, condition, warranty,
            location, delivery, desc, image_url
        ) = prod_tuple

        # Check for duplicate by SKU or Title
        existing = db.query(Product).filter(
            or_(Product.sku == sku, Product.title == title)
        ).first()

        if existing:
            # If existing product lacked SKU, backfill SKU idempotently
            if not existing.sku:
                existing.sku = sku
                db.flush()
            continue

        cat = categories_by_slug.get(cat_slug)
        if not cat:
            logger.warning("Category '%s' not found for product %s. Skipping.", cat_slug, sku)
            continue

        seller = sellers.get(seller_email, fallback_seller)

        p = Product(
            seller_id=seller.id,
            category_id=cat.id,
            title=title,
            description=desc,
            brand=brand,
            model=model,
            sku=sku,
            price=price,
            private_min_price=private_min,
            stock=stock,
            condition=condition,
            warranty=warranty,
            location=location,
            delivery_options=delivery,
            status=ProductStatus.ACTIVE.value
        )
        db.add(p)
        db.flush()

        if image_url:
            img = ProductImage(
                product_id=p.id,
                image_url=image_url,
                is_primary=True
            )
            db.add(img)

        added_count += 1

    db.commit()
    logger.info("Demo marketplace products checked: %d new products seeded.", added_count)
    return added_count
