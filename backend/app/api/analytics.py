"""
Analytics API endpoints for dashboard

Provides claim statistics, KPIs, and reporting data for the RCM dashboard
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)


router = APIRouter()


# Response Models
class ClaimStatusFunnel(BaseModel):
    """Claim status funnel counts"""
    ready_to_bill: int = 0
    generated: int = 0
    submitted: int = 0
    accepted: int = 0
    rejected: int = 0
    paid: int = 0
    denied: int = 0
    pending_ar: int = 0


class ClaimKPIs(BaseModel):
    """Key Performance Indicators for claims"""
    first_pass_acceptance_rate: float = 0.0  # Percentage
    denial_rate: float = 0.0  # Percentage
    average_days_in_ar: float = 0.0  # Days
    total_claims_last_30_days: int = 0
    total_charges_last_30_days: float = 0.0
    total_payments_last_30_days: float = 0.0


class DenialReason(BaseModel):
    """Denial reason with count"""
    reason: str
    count: int
    percentage: float


class RevenueSnapshot(BaseModel):
    """Revenue snapshot for time period"""
    total_charges_billed: float = 0.0
    total_payments_received: float = 0.0
    total_adjustments: float = 0.0
    outstanding_ar: float = 0.0
    collection_rate: float = 0.0  # Percentage


@router.get("/claims/status-funnel", response_model=ClaimStatusFunnel)
async def get_claim_status_funnel(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get claim status funnel counts
    
    Returns counts of claims in each status category for visualization
    """
    clinic_id = auth_context.clinic_id
    
    # In production, query database:
    # claims = db.query(ClaimRecord).filter_by(clinic_id=clinic_id)
    # counts = claims.group_by(status).count()
    
    # Mock data for now
    funnel = ClaimStatusFunnel(
        ready_to_bill=15,
        generated=8,
        submitted=42,
        accepted=35,
        rejected=3,
        paid=120,
        denied=7,
        pending_ar=18
    )
    
    return funnel


@router.get("/claims/kpis", response_model=ClaimKPIs)
async def get_claim_kpis(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get key performance indicators for claims
    
    Calculates critical RCM metrics for the specified time period
    """
    clinic_id = auth_context.clinic_id
    
    # In production, calculate from database:
    # start_date = datetime.now() - timedelta(days=days)
    # claims = db.query(ClaimRecord).filter(
    #     ClaimRecord.clinic_id == clinic_id,
    #     ClaimRecord.generated_date >= start_date
    # )
    # 
    # fpar = (accepted_claims / submitted_claims) * 100
    # denial_rate = (denied_claims / processed_claims) * 100
    # avg_days = average of (paid_date - submitted_date)
    
    # Mock KPIs
    kpis = ClaimKPIs(
        first_pass_acceptance_rate=92.5,  # 92.5% FPAR
        denial_rate=5.2,  # 5.2% denial rate
        average_days_in_ar=18.3,  # 18.3 days average
        total_claims_last_30_days=248,
        total_charges_last_30_days=45750.00,
        total_payments_last_30_days=38200.00
    )
    
    return kpis


@router.get("/claims/denial-reasons", response_model=List[DenialReason])
async def get_top_denial_reasons(
    limit: int = Query(10, ge=1, le=50, description="Number of top reasons to return"),
    days: int = Query(90, ge=1, le=365, description="Number of days to analyze"),
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get top denial reasons with counts
    
    Identifies most common reasons for claim denials to help improve processes
    """
    clinic_id = auth_context.clinic_id
    
    # In production:
    # start_date = datetime.now() - timedelta(days=days)
    # denial_reasons = db.query(
    #     ClaimRecord.denial_reason,
    #     func.count(ClaimRecord.id).label('count')
    # ).filter(
    #     ClaimRecord.clinic_id == clinic_id,
    #     ClaimRecord.status == 'denied',
    #     ClaimRecord.denied_date >= start_date
    # ).group_by(ClaimRecord.denial_reason).order_by(desc('count')).limit(limit)
    
    # Mock data
    total_denials = 28
    reasons = [
        DenialReason(reason="Missing or invalid authorization", count=8, percentage=28.6),
        DenialReason(reason="Patient not eligible at time of service", count=6, percentage=21.4),
        DenialReason(reason="Duplicate claim", count=4, percentage=14.3),
        DenialReason(reason="Missing or invalid diagnosis code", count=3, percentage=10.7),
        DenialReason(reason="Service not covered by plan", count=3, percentage=10.7),
        DenialReason(reason="Incorrect patient information", count=2, percentage=7.1),
        DenialReason(reason="Provider not in network", count=1, percentage=3.6),
        DenialReason(reason="Other", count=1, percentage=3.6)
    ]
    
    return reasons[:limit]


@router.get("/claims/revenue-snapshot", response_model=RevenueSnapshot)
async def get_revenue_snapshot(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get revenue snapshot for specified time period
    
    Provides financial summary including charges, payments, and outstanding AR
    """
    clinic_id = auth_context.clinic_id
    
    # In production:
    # start_date = datetime.now() - timedelta(days=days)
    # claims = db.query(ClaimRecord).filter(
    #     ClaimRecord.clinic_id == clinic_id,
    #     ClaimRecord.generated_date >= start_date
    # )
    # 
    # total_charges = sum(claim.claim_amount for claim in claims)
    # total_payments = sum(claim.approved_amount for claim in claims.filter(status='paid'))
    # total_adjustments = total_charges - (total_payments + outstanding_ar)
    # collection_rate = (total_payments / total_charges) * 100
    
    # Mock data
    snapshot = RevenueSnapshot(
        total_charges_billed=45750.00,
        total_payments_received=38200.00,
        total_adjustments=3350.00,
        outstanding_ar=4200.00,
        collection_rate=83.5  # 83.5% collection rate
    )
    
    return snapshot


@router.get("/claims/trends")
async def get_claim_trends(
    metric: str = Query("volume", regex="^(volume|charges|denials)$"),
    days: int = Query(90, ge=7, le=365),
    interval: str = Query("week", regex="^(day|week|month)$"),
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get time-series trend data for claims
    
    Returns trend data for visualization (volume, charges, or denial rates over time)
    """
    clinic_id = auth_context.clinic_id
    
    # In production: generate time-series data from database
    # Group claims by date/week/month and calculate metrics
    
    # Mock trend data
    if metric == "volume":
        data = [
            {"period": "Week 1", "value": 52},
            {"period": "Week 2", "value": 58},
            {"period": "Week 3", "value": 61},
            {"period": "Week 4", "value": 55},
            {"period": "Week 5", "value": 63},
            {"period": "Week 6", "value": 59}
        ]
    elif metric == "charges":
        data = [
            {"period": "Week 1", "value": 7800.00},
            {"period": "Week 2", "value": 8700.00},
            {"period": "Week 3", "value": 9150.00},
            {"period": "Week 4", "value": 8250.00},
            {"period": "Week 5", "value": 9450.00},
            {"period": "Week 6", "value": 8850.00}
        ]
    else:  # denials
        data = [
            {"period": "Week 1", "value": 4.2},
            {"period": "Week 2", "value": 5.1},
            {"period": "Week 3", "value": 3.8},
            {"period": "Week 4", "value": 6.2},
            {"period": "Week 5", "value": 4.9},
            {"period": "Week 6", "value": 5.3}
        ]
    
    return {
        "metric": metric,
        "interval": interval,
        "days": days,
        "data": data
    }


@router.get("/claims/summary")
async def get_claims_summary(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get comprehensive claims summary for dashboard homepage
    
    Combines multiple metrics into single response for efficient dashboard loading
    """
    clinic_id = auth_context.clinic_id
    
    # Call other analytics functions
    funnel = await get_claim_status_funnel(auth_context, db)
    kpis = await get_claim_kpis(30, auth_context, db)
    revenue = await get_revenue_snapshot(30, auth_context, db)
    
    return {
        "status_funnel": funnel.dict(),
        "kpis": kpis.dict(),
        "revenue_snapshot": revenue.dict(),
        "generated_at": datetime.utcnow().isoformat()
    }

