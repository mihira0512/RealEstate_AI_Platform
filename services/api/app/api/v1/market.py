"""
Market Intelligence Endpoints
Trends, forecasts, suburb analytics
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timedelta
import logging

from app.schemas.schemas import MarketTrendResponse, MarketForecastResponse
from app.db.base import get_db
from app.db.models import TemporalMarketTrends

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/market/trends/{suburb}")
async def get_market_trends(suburb: str, months: int = 24, db: AsyncSession = Depends(get_db)):
    """
    Get historical market trends for a suburb
    
    - **suburb**: Suburb name
    - **months**: Number of months of history (default: 24)
    """
    try:
        query = select(TemporalMarketTrends).where(
            TemporalMarketTrends.suburb == suburb
        ).order_by(desc(TemporalMarketTrends.month)).limit(months)
        
        result = await db.execute(query)
        trends = result.scalars().all()
        
        if not trends:
            raise HTTPException(status_code=404, detail=f"No trends found for {suburb}")
        
        return {
            "suburb": suburb,
            "trends": sorted(trends, key=lambda x: x.month),
            "count": len(trends),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Market trends error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/market/forecast/{suburb}")
async def get_market_forecast(suburb: str, months_ahead: int = 12, db: AsyncSession = Depends(get_db)):
    """
    Get market forecast for a suburb
    
    - **suburb**: Suburb name
    - **months_ahead**: Forecast horizon (default: 12 months)
    """
    try:
        # Get recent history
        query = select(TemporalMarketTrends).where(
            TemporalMarketTrends.suburb == suburb
        ).order_by(desc(TemporalMarketTrends.month)).limit(12)
        
        result = await db.execute(query)
        history = result.scalars().all()
        
        if not history:
            raise HTTPException(status_code=404, detail=f"No data for {suburb}")
        
        # Simple forecast (exponential smoothing - can be replaced with ML model)
        recent_prices = [t.median_price for t in sorted(history, key=lambda x: x.month)]
        average_growth = sum([t.price_growth_12m or 0 for t in history]) / len(history)
        
        forecasts = []
        last_price = recent_prices[-1] if recent_prices else 0
        
        for i in range(1, months_ahead + 1):
            forecast_price = last_price * (1 + average_growth / 12)
            forecast_month = (datetime.now() + timedelta(days=30*i)).strftime("%Y-%m")
            
            forecasts.append({
                "month": forecast_month,
                "predicted_median_price": forecast_price,
                "growth_forecast": average_growth,
            })
            last_price = forecast_price
        
        return {
            "suburb": suburb,
            "forecasts": forecasts,
            "based_on_months": len(history),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Market forecast error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/market/top-suburbs")
async def get_top_suburbs(metric: str = "growth", limit: int = 10, db: AsyncSession = Depends(get_db)):
    """
    Get top suburbs by metric
    
    - **metric**: 'growth', 'price', 'volume' (default: growth)
    - **limit**: Number of suburbs (default: 10)
    """
    try:
        # Get latest trends
        latest_date = select(TemporalMarketTrends.month).order_by(
            desc(TemporalMarketTrends.month)
        ).limit(1)
        
        result = await db.execute(latest_date)
        latest = result.scalar()
        
        if metric == "growth":
            query = select(TemporalMarketTrends).where(
                TemporalMarketTrends.month == latest
            ).order_by(desc(TemporalMarketTrends.price_growth_12m)).limit(limit)
        elif metric == "price":
            query = select(TemporalMarketTrends).where(
                TemporalMarketTrends.month == latest
            ).order_by(desc(TemporalMarketTrends.median_price)).limit(limit)
        else:  # volume
            query = select(TemporalMarketTrends).where(
                TemporalMarketTrends.month == latest
            ).order_by(desc(TemporalMarketTrends.sales_volume)).limit(limit)
        
        result = await db.execute(query)
        suburbs = result.scalars().all()
        
        return {
            "metric": metric,
            "suburbs": suburbs,
            "as_of": latest,
        }
    except Exception as e:
        logger.error(f"Top suburbs error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
