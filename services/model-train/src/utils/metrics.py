"""
Metrics and Evaluation
Price prediction metrics, ranking quality, etc.
"""
import torch
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, mean_absolute_percentage_error
import logging

logger = logging.getLogger(__name__)


def compute_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute RMSE"""
    return np.sqrt(mean_squared_error(y_true, y_pred))


def compute_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute MAE"""
    return mean_absolute_error(y_true, y_pred)


def compute_r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute R² score"""
    return r2_score(y_true, y_pred)


def compute_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute MAPE"""
    return mean_absolute_percentage_error(y_true, y_pred)


def compute_all_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute all metrics"""
    return {
        "rmse": compute_rmse(y_true, y_pred),
        "mae": compute_mae(y_true, y_pred),
        "r2": compute_r2(y_true, y_pred),
        "mape": compute_mape(y_true, y_pred),
    }


def log_metrics(metrics: dict, stage: str = "val"):
    """Log metrics"""
    logger.info(f"{stage.upper()} Metrics:")
    for key, value in metrics.items():
        logger.info(f"  {key}: {value:.4f}")
