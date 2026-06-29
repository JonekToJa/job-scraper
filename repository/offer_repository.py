from typing import List, Optional, Dict, Tuple
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from models.offer import Offer as OfferModel
from schemas.offer import Offer, OfferOutput, OfferListOutput
from schemas.tag import TagOutput
from enums.status import OfferStatus, ACTIVE_STATUSES, PURSUED_STATUSES


class OfferRepository:

    def __init__(self, session: Session):
        """
        Initializes the OfferRepository with a database session.

        Args:
            session (sqlalchemy.orm.Session): The database session to use for operations.
        """
        self.session = session

    def create(self, data: Offer, website: str, tag: Optional[str]) -> None:
        """
        Creates a new offer in the database.

        Args:
            data (Offer): The offer data to be saved.
            website (str): The website where the offer was found.
        """
        db_offer = OfferModel(
            title=data.title,
            url=data.url,
            page=website,
            check=False,
            tag=tag,
            status=OfferStatus.NEW.value,
            expired=False,
        )
        self.session.add(db_offer)
        self.session.commit()
        self.session.refresh(db_offer)
        return

    def offer_exists_by_url(self, url: str) -> bool:
        """Checks if an offer with the given URL already exists in the database."""
        return self.session.query(OfferModel).filter(OfferModel.url == url).first() is not None

    def offer_exists_by_id(self, _id: int) -> bool:
        """Checks if an offer with the given ID exists in the database."""
        return self.session.query(OfferModel).filter(OfferModel.id == _id).first() is not None

    # ------------------------------------------------------------------ #
    # Status / application tracking
    # ------------------------------------------------------------------ #
    def update_status(self, _id: int, status: str) -> bool:
        """Move an offer to a new application stage, stamping timestamps."""
        offer = self.session.query(OfferModel).filter(OfferModel.id == _id).first()
        if offer is None:
            return False

        offer.status = status
        now = datetime.utcnow()
        if status == OfferStatus.VISITED.value and offer.visited_at is None:
            offer.visited_at = now
        if status == OfferStatus.APPLIED.value and offer.applied_at is None:
            offer.applied_at = now
        # Re-engaging an offer (or pursuing it) clears any expiry flag.
        if status in PURSUED_STATUSES or status in ACTIVE_STATUSES:
            offer.expired = False

        offer.check = status != OfferStatus.NEW.value
        self.session.commit()
        return True

    def mark_visited(self, _id: int) -> bool:
        """Record that the user opened the offer; promote NEW/INTERESTED to VISITED."""
        offer = self.session.query(OfferModel).filter(OfferModel.id == _id).first()
        if offer is None:
            return False

        if offer.visited_at is None:
            offer.visited_at = datetime.utcnow()
        if offer.status in (OfferStatus.NEW.value, OfferStatus.INTERESTED.value):
            offer.status = OfferStatus.VISITED.value
        offer.check = True
        self.session.commit()
        return True

    def update_notes(self, _id: int, notes: str) -> bool:
        offer = self.session.query(OfferModel).filter(OfferModel.id == _id).first()
        if offer is None:
            return False
        offer.notes = notes
        self.session.commit()
        return True

    def get_status_counts(self) -> Dict[str, int]:
        """Counts per status (active only), an `expired` count, and `all` (active total)."""
        rows = (
            self.session.query(OfferModel.status, func.count(OfferModel.id))
            .filter(OfferModel.expired.is_(False))
            .group_by(OfferModel.status)
            .all()
        )
        counts: Dict[str, int] = {status: 0 for status in OfferStatus.values()}
        for status, count in rows:
            counts[status] = count

        expired_count = (
            self.session.query(func.count(OfferModel.id))
            .filter(OfferModel.expired.is_(True))
            .scalar()
        )
        counts["expired"] = expired_count
        # "all" = active board: everything not blacklisted and not expired.
        counts["all"] = sum(
            c for s, c in counts.items()
            if s not in ("expired", "all", OfferStatus.BLACKLISTED.value)
        )
        return counts

    # ------------------------------------------------------------------ #
    # Liveness / expiry
    # ------------------------------------------------------------------ #
    def get_active_offers(self) -> List[Tuple[int, str]]:
        """(id, url) for offers worth liveness-checking: active stage, not yet expired."""
        rows = (
            self.session.query(OfferModel.id, OfferModel.url)
            .filter(OfferModel.status.in_(list(ACTIVE_STATUSES)))
            .filter(OfferModel.expired.is_(False))
            .all()
        )
        return [(r[0], r[1]) for r in rows]

    def mark_expired(self, ids: List[int]) -> int:
        if not ids:
            return 0
        now = datetime.utcnow()
        updated = (
            self.session.query(OfferModel)
            .filter(OfferModel.id.in_(ids))
            .update(
                {OfferModel.expired: True, OfferModel.last_checked_at: now},
                synchronize_session=False,
            )
        )
        self.session.commit()
        return updated

    def touch_checked(self, ids: List[int]) -> None:
        """Record that these offers were just liveness-checked (and found alive)."""
        if not ids:
            return
        self.session.query(OfferModel).filter(OfferModel.id.in_(ids)).update(
            {OfferModel.last_checked_at: datetime.utcnow()}, synchronize_session=False
        )
        self.session.commit()

    # ------------------------------------------------------------------ #
    # Reads
    # ------------------------------------------------------------------ #
    def get_unique_tags(self) -> List[TagOutput]:
        unique_tags = self.session.query(OfferModel.tag).distinct().all()
        return [TagOutput(name=tag[0]) for tag in unique_tags if tag[0] is not None]

    def get_all(
            self,
            page: int = 1,
            page_limit: int = 50,
            query: str = None,
            tag: Optional[str] = None,
            status: Optional[str] = None,
    ) -> OfferListOutput:
        """
        Paginated offers with filtering by title, tag and application status.

        Status semantics:
          - a concrete stage (e.g. "applied")  -> just that stage, non-expired
          - "expired"                          -> only expired offers
          - "blacklisted"                      -> only blacklisted offers
          - None / "all"                       -> the active board: everything
            except blacklisted and expired
        """
        offers = self.session.query(OfferModel)

        if query:
            offers = offers.filter(OfferModel.title.ilike(f"%{query}%"))

        if tag is not None and tag != "all":
            offers = offers.filter(OfferModel.tag == tag)

        if status == "expired":
            offers = offers.filter(OfferModel.expired.is_(True))
        elif status and status != "all":
            offers = offers.filter(
                OfferModel.status == status,
                OfferModel.expired.is_(False),
            )
        else:  # active board
            offers = offers.filter(
                OfferModel.expired.is_(False),
                OfferModel.status != OfferStatus.BLACKLISTED.value,
            )

        total_offers = offers.with_entities(func.count(OfferModel.id)).scalar()

        offers = offers.order_by(desc(OfferModel.created_at))

        total_pages = (total_offers + page_limit - 1) // page_limit if total_offers else 0
        prev_page = page - 1 if page > 1 else None
        next_page = page + 1 if page < total_pages else None

        offset = (page - 1) * page_limit if page > 0 else 0
        rows = offers.offset(offset).limit(page_limit).all()

        offers_list = [OfferOutput(**offer.__dict__) for offer in rows]

        return OfferListOutput(
            offers=offers_list,
            prev_page=prev_page,
            next_page=next_page,
            query=query,
        )
