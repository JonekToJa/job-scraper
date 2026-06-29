from utils.get_config import get_config

config = get_config()
export_type = config["export_type"]

if export_type != "db":
    raise Exception("Export type not supported, set export_type to 'db' in config.json to run server")

from fastapi import FastAPI, Request, Depends, Query
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from service.offer_service import OfferService
from config.database import get_db
from typing import Optional
from utils.ensure_schema import init_db
from schemas.offer_status import OfferStatusUpdate, OfferVisitUpdate, OfferNotesUpdate
from enums.status import STATUS_ORDER


init_db()

app = FastAPI(
    debug=True,  # Always set to True because this app works only in local mode
    title="Job scraper"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.post("/offer_status")
def update_offer_status(data: OfferStatusUpdate, session: Session = Depends(get_db)):
    """Move an offer to a new application stage (incl. rejected / blacklisted)."""
    return {"ok": OfferService(session).update_status(data.offer_id, data.status)}


@app.post("/offer_visit")
def mark_offer_visited(data: OfferVisitUpdate, session: Session = Depends(get_db)):
    """Record that the user opened an offer's link (promotes New/Interested to Visited)."""
    return {"ok": OfferService(session).mark_visited(data.offer_id)}


@app.post("/offer_notes")
def update_offer_notes(data: OfferNotesUpdate, session: Session = Depends(get_db)):
    return {"ok": OfferService(session).update_notes(data.offer_id, data.notes)}


@app.get("/", response_class=HTMLResponse)
def get_all(
        request: Request,
        session: Session = Depends(get_db),
        page: int = Query(1),
        page_limit: int = Query(50),
        query: Optional[str] = Query(None),
        tag: Optional[str] = Query(None),
        status: Optional[str] = Query(None),
):

    offer_service = OfferService(session)

    offers = offer_service.get_all(
        page=page,
        page_limit=page_limit,
        query=query,
        tag=tag,
        status=status,
    )

    tags = offer_service.get_unique_tags()
    status_counts = offer_service.get_status_counts()

    return templates.TemplateResponse(
        request=request,
        name="get_all.html",
        context={
            "offers": offers,
            "tags": tags,
            "statuses": STATUS_ORDER,
            "status_counts": status_counts,
            "current_status": status or "all",
            "current_tag": tag or "all",
            "current_query": query or "",
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)
