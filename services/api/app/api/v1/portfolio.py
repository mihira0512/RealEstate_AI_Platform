"""
Portfolio Simulation & Investment Endpoints
ROI calculations, risk metrics
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.schemas.schemas import PortfolioSimulationRequest, PortfolioSimulationResponse
from app.db.base import get_db
from app.utils.portfolio_utils import PortfolioUtils

logger = logging.getLogger(__name__)
router = APIRouter()
portfolio_utils = PortfolioUtils()


@router.post("/portfolio/simulate", response_model=PortfolioSimulationResponse)
async def simulate_portfolio(
    request: PortfolioSimulationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Simulate portfolio returns
    
    - **properties**: List of properties with purchase details
    - **holding_period_years**: Investment horizon (default: 5)
    - **scenario**: 'baseline', 'bull', or 'bear' market scenario
    """
    try:
        # Convert Pydantic models to dicts
        from typing import cast, Dict, Any
        properties_dict: List[Dict[str, Any]] = [prop.dict() if hasattr(prop, 'dict') else dict(prop) for prop in request.properties]
        simulation = await portfolio_utils.simulate_portfolio(
            properties_dict,
            request.holding_period_years,
            request.scenario,
            db
        )
        return simulation
    except Exception as e:
        logger.error(f"Portfolio simulation error: {e}")
        raise HTTPException(status_code=500, detail="Simulation error")


from typing import List, Optional

@router.get("/portfolio/risk-metrics")
async def get_risk_metrics(portfolio_ids: Optional[List[int]] = None, db: AsyncSession = Depends(get_db)):
    """Calculate portfolio risk metrics"""
    try:
        metrics = await portfolio_utils.calculate_risk_metrics(portfolio_ids, db)
        return metrics
    except Exception as e:
        logger.error(f"Risk metrics error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/portfolio/optimization")
async def optimize_portfolio(budget: float, city: str = "Melbourne", db: AsyncSession = Depends(get_db)):
    """
    Get optimized property recommendations
    
    - **budget**: Investment budget in AUD
    - **city**: Target city
    """
    try:
        recommendations = await portfolio_utils.get_recommendations(budget, city, db)
        return recommendations
    except Exception as e:
        logger.error(f"Optimization error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
