from sqlalchemy import Column, String, Integer, DateTime, func, Boolean

from config.database import Base
from enums.status import OfferStatus


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False, unique=True)
    page = Column(String, nullable=False)
    check = Column(Boolean, default=False)  # legacy "seen" flag, superseded by status
    tag = Column(String, nullable=True)
    created_at = Column(DateTime, default=func.now())

    # --- Application tracking ---
    status = Column(
        String,
        nullable=False,
        default=OfferStatus.NEW.value,
        server_default=OfferStatus.NEW.value,
    )
    expired = Column(Boolean, nullable=False, default=False, server_default="0")
    visited_at = Column(DateTime, nullable=True)
    applied_at = Column(DateTime, nullable=True)
    last_checked_at = Column(DateTime, nullable=True)
    notes = Column(String, nullable=True)
