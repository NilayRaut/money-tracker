"""
BOA-Tracker API Endpoints
API routes for frontend consumption
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from datetime import datetime

router = APIRouter()


@router.get("/transactions")
async def get_transactions(
    category: str = None,
    merchant: str = None,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Get transactions with optional filters"""
    # This will be implemented in Phase 4
    return []


@router.get("/budget")
async def get_budget() -> Dict[str, Any]:
    """Get current month's budget data"""
    # This will be implemented in Phase 4
    return {
        "month": datetime.now().strftime("%Y-%m"),
        "total_spent": 0,
        "food_spent": 0,
        "income": 0,
        "monthly_budget": 1200,
        "food_weekly_limit": 80,
        "days_left": 30 - datetime.now().day,
        "projection": 0
    }


@router.get("/takeout")
async def get_takeout() -> Dict[str, Any]:
    """Get current week's takeout data"""
    # This will be implemented in Phase 4
    return {
        "week_start": datetime.now().strftime("%Y-%m-%d"),
        "week_spent": 0,
        "weekly_limit": 80,
        "orders": []
    }


@router.get("/subscriptions")
async def get_subscriptions() -> List[Dict[str, Any]]:
    """Get detected subscriptions"""
    # This will be implemented in Phase 4
    return []


@router.get("/week-over-week")
async def get_week_over_week() -> List[Dict[str, Any]]:
    """Get week-over-week comparison"""
    # This will be implemented in Phase 4
    return []


# API endpoints will be fully implemented in Phase 4
