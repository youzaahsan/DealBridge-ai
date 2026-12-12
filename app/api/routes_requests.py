from typing import List, Optional
from fastapi import APIRouter, Depends, Request, Query, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models.users import User
from app.schemas.buyer_requests import BuyerRequestCreate, BuyerRequestOut
from app.schemas.matching import MatchResultOut, MatchingWeights
from app.services.buyer_request_service import (
    create_buyer_request, get_buyer_request, list_buyer_requests
)
from app.services.matching_service import run_deterministic_matching
from app.core.permissions import get_current_user
from app.core.rate_limit import rate_limiter
from app.core.config import settings

router = APIRouter(prefix="/buyer-requests", tags=["Buyer Requests"])

@router.post("", response_model=BuyerRequestOut, status_code=status.HTTP_201_CREATED)
def submit_buyer_request(
    request: Request,
    req_data: BuyerRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ip = rate_limiter.get_client_ip(request)
    rate_limiter.check_rate_limit("general_api", str(current_user.id), settings.GENERAL_RATE_LIMIT_MAX, settings.GENERAL_RATE_LIMIT_WINDOW)
    buyer_req = create_buyer_request(db, current_user, req_data, auto_analyze=True, ip_address=ip)
    # Automatically compute initial matches
    run_deterministic_matching(db, buyer_req)
    return buyer_req

@router.get("", response_model=List[BuyerRequestOut])
def get_all_buyer_requests(
    my_requests: bool = Query(False),
    status: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    buyer_id = current_user.id if my_requests else None
    requests, _ = list_buyer_requests(db, buyer_id=buyer_id, status=status, category_id=category_id, page=page, page_size=page_size)
    return requests

@router.get("/{request_id}", response_model=BuyerRequestOut)
def get_single_buyer_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    return get_buyer_request(db, request_id)

@router.post("/{request_id}/match", response_model=List[MatchResultOut])
def match_products_for_request(
    request_id: int,
    weights: Optional[MatchingWeights] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    buyer_req = get_buyer_request(db, request_id)
    matches = run_deterministic_matching(db, buyer_req, custom_weights=weights)
    return matches
