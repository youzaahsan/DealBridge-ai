"""
DealBridge AI — Demo Marketplace Products & Sellers Seed Script

Usage:
    python seed_demo.py

This script safely and idempotently seeds realistic demo sellers and marketplace
products across all existing categories in DealBridge AI without creating duplicates.
"""

import sys
import logging
from app.database.connection import SessionLocal, engine, Base
from app.services.product_service import seed_categories_if_empty
from app.services.demo_seed_service import seed_demo_products_if_empty, seed_demo_sellers_if_empty
from app.database.models import Category, Product, User

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("dealbridge.seed")

def main():
    logger.info("Initializing DealBridge database connection...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Seed categories
        seed_categories_if_empty(db)
        cat_count = db.query(Category).count()
        logger.info("Marketplace categories verified: %d active categories.", cat_count)

        # 2. Seed sellers
        sellers = seed_demo_sellers_if_empty(db)
        logger.info("Demo sellers verified: %d sellers available.", len(sellers))

        # 3. Seed demo products
        new_count = seed_demo_products_if_empty(db)
        total_products = db.query(Product).count()

        logger.info("=" * 60)
        logger.info("SEED SUMMARY:")
        logger.info("  - New products added this run: %d", new_count)
        logger.info("  - Total marketplace products in DB: %d", total_products)
        logger.info("  - Total categories: %d", cat_count)
        logger.info("=" * 60)

        # Print per-category breakdown
        categories = db.query(Category).order_by(Category.name.asc()).all()
        for c in categories:
            count = db.query(Product).filter(Product.category_id == c.id).count()
            logger.info("  * %-25s: %2d items", c.name, count)

        print("\n[SUCCESS] DealBridge AI demo marketplace data successfully seeded!")

    except Exception as e:
        logger.error("Error during seeding: %s", str(e), exc_info=True)
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    main()
