from enum import Enum
from typing import List


class OfferStatus(str, Enum):
    """
    Application-tracking stages for a scraped offer.

    Flow: NEW -> INTERESTED -> VISITED -> APPLIED -> INTERVIEW -> OFFER
    with REJECTED and BLACKLISTED as terminal states.
    """
    NEW = "new"
    INTERESTED = "interested"
    VISITED = "visited"
    APPLIED = "applied"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    BLACKLISTED = "blacklisted"

    @classmethod
    def values(cls) -> List[str]:
        return [s.value for s in cls]


# Ordered list used to render the status tabs / columns in the UI.
STATUS_ORDER: List[str] = OfferStatus.values()

# Stages considered "active candidates" — these are the ones a scrape
# liveness-checks and the ones hidden once they expire.
ACTIVE_STATUSES = {
    OfferStatus.NEW.value,
    OfferStatus.INTERESTED.value,
    OfferStatus.VISITED.value,
}

# Stages the user has invested in — never auto-expired or hidden by liveness.
PURSUED_STATUSES = {
    OfferStatus.APPLIED.value,
    OfferStatus.INTERVIEW.value,
    OfferStatus.OFFER.value,
}
