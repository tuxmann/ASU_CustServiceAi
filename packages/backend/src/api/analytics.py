"""
Analytics Endpoints

Provides endpoints for routing analytics and system statistics.
"""

import logging
from typing import Optional
from datetime import datetime, timedelta, UTC

from fastapi import APIRouter, HTTPException, Query, status

from .models import RoutingStatistics
from ..logging.analytics import RoutingAnalytics

logger = logging.getLogger(__name__)

# Create analytics router
analytics_router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])

# Global analytics instance (will be initialized in main.py)
_routing_analytics: RoutingAnalytics = None


def set_routing_analytics(analytics: RoutingAnalytics):
    """
    Set the global routing analytics instance.
    
    Args:
        analytics: RoutingAnalytics instance to use
    """
    global _routing_analytics
    _routing_analytics = analytics


def get_routing_analytics() -> RoutingAnalytics:
    """
    Get the global routing analytics instance.
    
    Returns:
        RoutingAnalytics instance
        
    Raises:
        HTTPException: If analytics not initialized
    """
    if _routing_analytics is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Routing analytics not initialized",
        )
    return _routing_analytics


@analytics_router.get(
    "/routing",
    response_model=RoutingStatistics,
    summary="Get Routing Statistics",
    description="Returns aggregated routing statistics including queries per agent, "
                "confidence scores, and response times",
)
async def get_routing_statistics(
    days: Optional[int] = Query(
        default=7,
        description="Number of days to include in statistics (default: 7)",
        ge=1,
        le=365,
    ),
) -> RoutingStatistics:
    """
    Get routing statistics for a specified time period.
    
    Args:
        days: Number of days to include in statistics
        
    Returns:
        RoutingStatistics with aggregated data
    """
    analytics = get_routing_analytics()
    
    try:
        # Calculate date range (timezone-aware)
        end_date = datetime.now(UTC)
        start_date = end_date - timedelta(days=days)
        
        # Get statistics
        stats = analytics.get_routing_statistics(
            start_date=start_date,
            end_date=end_date,
        )
        
        logger.info(f"Retrieved routing statistics for last {days} days")
        
        return RoutingStatistics(**stats)
        
    except Exception as e:
        logger.error(f"Error retrieving routing statistics: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve routing statistics",
        )

