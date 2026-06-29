from typing import Optional, List, Dict, Tuple

from sqlalchemy.orm import Session
from fastapi import HTTPException

from repository.offer_repository import OfferRepository
from schemas.offer import Offer, OfferListOutput
from schemas.tag import TagOutput
from enums.status import OfferStatus


class OfferService:
    def __init__(self, session: Session):
        """
        Initializes the OfferService with a database session.

        Args:
            session (sqlalchemy.orm.Session): The database session to use for operations.
        """
        self.repository = OfferRepository(session)

    def create(self, data: Offer, website: str, tag: Optional[str]) -> None:
        """Creates a new offer in the database, checking for duplicates first."""
        if self.repository.offer_exists_by_url(data.url):
            print(data.url)
            print("Offer exists in database")
            return

        self.repository.create(data, website, tag)
        print("Offer created")
        return

    def get_all(
            self,
            page: int = 1,
            page_limit: int = 50,
            query: str = None,
            tag: Optional[str] = None,
            status: Optional[str] = None,
    ) -> OfferListOutput:
        """Retrieves a paginated, filtered list of offers."""
        return self.repository.get_all(page, page_limit, query, tag, status)

    def update_status(self, _id: int, status: str) -> bool:
        """Move an offer to a new application stage (validates the stage)."""
        if status not in OfferStatus.values():
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
        if not self.repository.update_status(_id, status):
            raise HTTPException(status_code=404, detail="Offer not found")
        return True

    def mark_visited(self, _id: int) -> bool:
        if not self.repository.mark_visited(_id):
            raise HTTPException(status_code=404, detail="Offer not found")
        return True

    def update_notes(self, _id: int, notes: str) -> bool:
        if not self.repository.update_notes(_id, notes or ""):
            raise HTTPException(status_code=404, detail="Offer not found")
        return True

    def get_unique_tags(self) -> List[TagOutput]:
        """Retrieves a list of unique tags."""
        return self.repository.get_unique_tags()

    def get_status_counts(self) -> Dict[str, int]:
        """Per-status counts used to render the tracker tabs."""
        return self.repository.get_status_counts()

    # --- liveness helpers (used by the scrape-time expiry refresh) ---
    def get_active_offers(self) -> List[Tuple[int, str]]:
        return self.repository.get_active_offers()

    def mark_expired(self, ids: List[int]) -> int:
        return self.repository.mark_expired(ids)

    def touch_checked(self, ids: List[int]) -> None:
        self.repository.touch_checked(ids)
