from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.offers import (
    OfferCreate, OfferCounter, OfferOut, NegotiationMessageCreate,
    NegotiationMessageOut
)
from app.schemas.deals import DealOut
from app.services.offer_service import (
    create_offer, counter_offer, send_negotiation_message,
    reject_offer, get_offer
)
from app.services.deal_order_service import accept_offer_and_create_deal
from app.core.permissions import get_current_user, require_seller
from app.core.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter(prefix="/offers", tags=["Offers & Negotiation"])

@router.post("", response_model=OfferOut, status_code=status.HTTP_201_CREATED)
def submit_offer(
    request: Request,
    offer_data: OfferCreate,
    current_user: User = Depends(require_seller),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    # Rate limit offer creation (10 requests/minute/authenticated user)
    rate_limiter.check_rate_limit(
        "offers",
        str(current_user.id),
        settings.OFFER_RATE_LIMIT_MAX,
        settings.OFFER_RATE_LIMIT_WINDOW
    )
    offer = create_offer(db, current_user, offer_data, ip_address=ip)
    return offer

@router.get("/{offer_id}", response_model=OfferOut)
def view_offer(
    offer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_offer(db, offer_id)

@router.post("/{offer_id}/counter", response_model=OfferOut)
def counter(
    request: Request,
    offer_id: int,
    counter_data: OfferCounter,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit(
        "offers",
        str(current_user.id),
        settings.OFFER_RATE_LIMIT_MAX,
        settings.OFFER_RATE_LIMIT_WINDOW
    )
    return counter_offer(db, offer_id, current_user, counter_data, ip_address=ip)

@router.post("/{offer_id}/message", response_model=NegotiationMessageOut)
def send_message(
    offer_id: int,
    msg_data: NegotiationMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return send_negotiation_message(db, offer_id, current_user, msg_data)

@router.post("/{offer_id}/reject", response_model=OfferOut)
def reject(
    request: Request,
    offer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    return reject_offer(db, offer_id, current_user, ip_address=ip)

@router.post("/{offer_id}/accept", response_model=DealOut)
def accept_offer(
    request: Request,
    offer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    # Accepting offer creates immutable deal snapshot
    deal = accept_offer_and_create_deal(db, offer_id, current_user, ip_address=ip)
    return deal
