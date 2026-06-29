from sqlalchemy import text

from config.database import engine

# Columns added for application tracking, with the DDL used when an older
# database.db is missing them. SQLAlchemy's create_all() only creates missing
# *tables*, never new columns, so existing databases need these ALTERs to gain
# the tracking fields without losing the offers already stored.
_OFFER_COLUMNS = {
    "status": "TEXT NOT NULL DEFAULT 'new'",
    "expired": "BOOLEAN NOT NULL DEFAULT 0",
    "visited_at": "DATETIME",
    "applied_at": "DATETIME",
    "last_checked_at": "DATETIME",
    "notes": "TEXT",
}


def ensure_offer_columns() -> None:
    """Add any tracking columns missing from an existing `offers` table."""
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(offers)"))}
        if not existing:
            return  # table doesn't exist yet; create_all will build it fresh
        for name, ddl in _OFFER_COLUMNS.items():
            if name not in existing:
                conn.execute(text(f"ALTER TABLE offers ADD COLUMN {name} {ddl}"))
                print(f"[schema] added column offers.{name}")


def init_db() -> None:
    """Create the offers table if needed, then make sure it has every column."""
    from models.offer import Offer  # local import to avoid an import cycle

    Offer.metadata.create_all(bind=engine)
    ensure_offer_columns()
