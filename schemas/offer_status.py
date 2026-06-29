from typing import Optional

from pydantic import BaseModel


class OfferStatusUpdate(BaseModel):
    """Move an offer to a new application stage (see enums.status.OfferStatus)."""

    offer_id: int
    status: str


class OfferVisitUpdate(BaseModel):
    """Mark that the user opened an offer's link."""

    offer_id: int


class OfferNotesUpdate(BaseModel):
    """Save free-text notes against an offer."""

    offer_id: int
    notes: Optional[str] = ""
