"""
Explainability Module for Model Interpretability
SHAP, Grad-CAM, and feature importance analysis
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import logging
from typing import Dict, List, Tuple, Optional, Union, Any
from pathlib import Path
import json
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    logger.warning("SHAP not available - install with: pip install shap")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


@dataclass
class FeatureImportance:
    """Feature importance result"""
    feature_name: str
    importance_score: float
    impact_direction: str  # 'positive' or 'negative'
    percentile_rank: float


class GradCAM:
    """Grad-CAM for generating visual explanations from images"""
    
    def __init__(self, model: nn.Module, target_layer: str):
        """
        Initialize Grad-CAM
        
        Args:
            model: Neural network model
            target_layer: Name of target layer for visualization
        """
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Register hooks
        self._register_hooks()
    
    def _register_hooks(self):
        """Register forward and backward hooks"""
        def forward_hook(module, input, output):
            self.activations = output.detach()
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0].detach()
        
        # Find and hook target layer
        for name, module in self.model.named_modules():
            if name == self.target_layer:
                module.register_forward_hook(forward_hook)
                module.register_full_backward_hook(backward_hook)
    
    def generate_cam(
        self,
        input_tensor: torch.Tensor,
        target_class: int = 0
    ) -> np.ndarray:
        """
        Generate class activation map
        
        Args:
            input_tensor: Input image tensor
            target_class: Target class for explanation
            
        Returns:
            np.ndarray: CAM heatmap
        """
        # Forward pass
        output = self.model(input_tensor)
        
        # Backward pass
        self.model.zero_grad()
        if isinstance(output, dict):
            # Multi-head output
            target = output['price'] if 'price' in output else list(output.values())[0]
        else:
            target = output
        
        target[0, target_class].backward()
        
        # Generate CAM
        if self.gradients is None or self.activations is None:
            raise ValueError("Gradients or activations not captured")
        gradients = self.gradients[0]
        activations = self.activations[0]
        
        weights = gradients.mean(dim=(1, 2))
        cam = (weights.unsqueeze(-1).unsqueeze(-1) * activations).sum(dim=0)
        cam = F.relu(cam)
        
        # Normalize
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
        
        return cam.cpu().numpy()


class SHAPExplainer:
    """SHAP-based model explainability"""
    
    def __init__(
        self,
        model: nn.Module,
        background_data: Optional[np.ndarray] = None,
        num_samples: int = 100
    ):
        """
        Initialize SHAP explainer
        
        Args:
            model: Model to explain
            background_data: Background data for SHAP
            num_samples: Number of samples for SHAP
        """
        self.model = model
        self.num_samples = num_samples
        self.explainer = None
        
        if SHAP_AVAILABLE and background_data is not None:
            self._init_shap(background_data)
    
    def _init_shap(self, background_data: np.ndarray):
        """Initialize SHAP explainer"""
        try:
            # Use KernelExplainer for model-agnostic explanation
            def predict_fn(X):
                X_tensor = torch.from_numpy(X).float()
                with torch.no_grad():
                    predictions = self.model(X_tensor)
                    if isinstance(predictions, dict):
                        return predictions['price'].numpy()
                    return predictions.numpy()
            
            if not SHAP_AVAILABLE:
                raise ImportError("SHAP not available")
            self.explainer = shap.KernelExplainer(
                predict_fn,
                shap.sample(background_data, min(100, len(background_data)))
            )
            logger.info("✓ SHAP explainer initialized")
        except Exception as e:
            logger.warning(f"SHAP initialization failed: {e}")
            self.explainer = None
    
    def explain_prediction(
        self,
        embedding: np.ndarray,
        feature_names: Optional[List[str]] = None
    ) -> Dict[str, Union[np.ndarray, List[str]]]:
        """
        Explain a single prediction using SHAP
        
        Args:
            embedding: Input embedding
            feature_names: Feature names for explanation
            
        Returns:
            Dict with SHAP values and feature names
        """
        if self.explainer is None:
            logger.warning("SHAP explainer not available")
            return {}
        
        try:
            embedding = embedding.reshape(1, -1)
            shap_values = self.explainer.shap_values(embedding)
            
            return {
                'shap_values': shap_values[0] if isinstance(shap_values, list) else shap_values[0],
                'feature_names': feature_names or [f'feature_{i}' for i in range(len(embedding[0]))],
                'base_value': self.explainer.expected_value
            }
        except Exception as e:
            logger.error(f"SHAP explanation failed: {e}")
            return {}


class ExplainabilityEngine:
    """
    Unified explainability engine combining multiple methods
    """
    
    def __init__(
        self,
        model: nn.Module,
        device: str = 'cuda'
    ):
        """
        Initialize explainability engine
        
        Args:
            model: Model to explain
            device: Computation device
        """
        self.model = model
        self.device = device
        self.model.eval()
        
        # Initialize explainers
        self.grad_cam = None
        self.shap_explainer = SHAPExplainer(model)
        
        # Feature names for embeddings
        self.feature_names = self._create_feature_names()
    
    def _create_feature_names(self) -> List[str]:
        """Create feature names for embeddings"""
        names = []
        
        # Text encoder (768D)
        names.extend([f'text_{i}' for i in range(768)])
        
        # Image encoder (1024D)
        names.extend([f'image_{i}' for i in range(1024)])
        
        # Tabular encoder (256D)
        names.extend([f'tabular_{i}' for i in range(256)])
        
        # Geo encoder (256D)
        names.extend([f'geo_{i}' for i in range(256)])
        
        return names
    
    def explain_prediction(
        self,
        embedding: Union[torch.Tensor, np.ndarray],
        include_shap: bool = True,
        include_importance: bool = True
    ) -> Dict:
        """
        Generate comprehensive explanation for prediction
        
        Args:
            embedding: Input embedding
            include_shap: Include SHAP explanations
            include_importance: Include feature importance
            
        Returns:
            Dict with multiple explanations
        """
        result = {
            'embedding_shape': embedding.shape if isinstance(embedding, np.ndarray) else embedding.shape,
            'predictions': self._get_predictions(embedding)
        }
        
        # Convert to numpy
        if isinstance(embedding, torch.Tensor):
            embedding = embedding.cpu().numpy()
        
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        
        # SHAP explanation
        if include_shap and SHAP_AVAILABLE:
            result['shap'] = self.shap_explainer.explain_prediction(
                embedding,
                self.feature_names
            )
        
        # Feature importance
        if include_importance:
            result['importance'] = self._compute_importance(embedding[0])
        
        # Modality contributions
        result['modality_importance'] = self._analyze_modalities(embedding[0])
        
        return result
    
    def _get_predictions(self, embedding: Union[torch.Tensor, np.ndarray]) -> Dict[str, float]:
        """Get model predictions"""
        if isinstance(embedding, np.ndarray):
            embedding = torch.from_numpy(embedding).float()
        
        if embedding.ndim == 1:
            embedding = embedding.unsqueeze(0)
        
        embedding = embedding.to(self.device)
        
        with torch.no_grad():
            predictions = self.model(embedding)
        
        return {
            k: float(v[0].item()) for k, v in predictions.items()
        }
    
    def _compute_importance(self, embedding: np.ndarray) -> List[FeatureImportance]:
        """Compute feature importance via perturbation"""
        baseline_pred = self._get_predictions(embedding)['price']
        importances = []
        
        # Sample features to perturb
        num_features = min(100, len(embedding))
        indices = np.random.choice(len(embedding), num_features, replace=False)
        
        for idx in indices:
            # Perturb feature
            perturbed = embedding.copy()
            perturbed[idx] = np.random.randn()
            
            # Get prediction
            perturbed_pred = self._get_predictions(perturbed)['price']
            
            # Calculate importance
            importance = abs(baseline_pred - perturbed_pred)
            direction = 'positive' if perturbed_pred > baseline_pred else 'negative'
            
            importances.append(FeatureImportance(
                feature_name=self.feature_names[idx],
                importance_score=float(importance),
                impact_direction=direction,
                percentile_rank=0.0
            ))
        
        # Sort by importance
        importances.sort(key=lambda x: x.importance_score, reverse=True)
        
        # Calculate percentile ranks
        max_importance = importances[0].importance_score if importances else 1.0
        for imp in importances:
            imp.percentile_rank = (imp.importance_score / max_importance) * 100
        
        return importances[:20]  # Top 20
    
    def _analyze_modalities(self, embedding: np.ndarray) -> Dict[str, float]:
        """Analyze contribution of each modality"""
        # Split embedding by modality
        text_emb = embedding[:768]
        image_emb = embedding[768:1792]
        tabular_emb = embedding[1792:2048]
        geo_emb = embedding[2048:]
        
        # Calculate norms as proxy for importance
        modalities = {
            'text': float(np.linalg.norm(text_emb)),
            'image': float(np.linalg.norm(image_emb)),
            'tabular': float(np.linalg.norm(tabular_emb)),
            'geo': float(np.linalg.norm(geo_emb))
        }
        
        # Normalize
        total = sum(modalities.values())
        return {k: (v / total * 100) for k, v in modalities.items()}
    
    def get_explanation_summary(
        self,
        embedding: Union[torch.Tensor, np.ndarray]
    ) -> str:
        """Get human-readable explanation summary"""
        explanation = self.explain_prediction(embedding)
        
        summary = "=== Prediction Explanation ===\n\n"
        
        # Predictions
        summary += "Predictions:\n"
        for key, value in explanation['predictions'].items():
            summary += f"  - {key}: {value:.2f}\n"
        
        # Modality importance
        summary += "\nModality Contributions:\n"
        for modality, importance in explanation['modality_importance'].items():
            summary += f"  - {modality}: {importance:.1f}%\n"
        
        # Top features
        if 'importance' in explanation and explanation['importance']:
            summary += "\nTop Contributing Features:\n"
            for i, imp in enumerate(explanation['importance'][:5], 1):
                summary += f"  {i}. {imp.feature_name} ({imp.importance_score:.4f})\n"
        
        return summary


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    logger.info("Testing explainability engine...")
    
    # Create dummy model for testing
    try:
        from services.model_train.src.models.fusion_model import MultimodalFusionModel
        model = MultimodalFusionModel()
    except ImportError:
        logger.warning("MultimodalFusionModel not available")
        import sys
        sys.exit(0)
    
    # Create engine
    engine = ExplainabilityEngine(model, device='cpu')
    
    # Test explanation
    embedding = torch.randn(2304)
    summary = engine.get_explanation_summary(embedding)
    logger.info(f"\n{summary}")
    
    logger.info("✓ Explainability engine working!")

    async def _compute_shap(self, property_id: int, db) -> List[Dict[str, Any]]:
        """Compute SHAP values for property"""
        # Mock implementation
        features = [
            {"feature_name": "distance_to_cbd_km", "impact_value": -52000, "direction": "negative"},
            {"feature_name": "bedrooms", "impact_value": 45000, "direction": "positive"},
            {"feature_name": "building_size_m2", "impact_value": 35000, "direction": "positive"},
            {"feature_name": "walkability_index", "impact_value": 28000, "direction": "positive"},
            {"feature_name": "building_age", "impact_value": -15000, "direction": "negative"},
        ]
        return features

    async def _compute_gradcam(self, property_id: int, db) -> Optional[str]:
        """Compute Grad-CAM for property images"""
        # Mock: return placeholder URL
        return f"/gradcam/property_{property_id}.png"

    async def _get_text_attention(self, property_id: int, db) -> Optional[List[Dict[str, Any]]]:
        """Extract text attention weights"""
        # Mock implementation
        return [
            {"phrase": "recently renovated", "weight": 0.32},
            {"phrase": "beautiful location", "weight": 0.28},
            {"phrase": "modern kitchen", "weight": 0.25},
        ]

    async def _get_geo_influence(self, property_id: int, db) -> Optional[str]:
        """Get geographic influence radius map"""
        return f"/geo_influence/property_{property_id}.geojson"

    async def _get_market_contribution(self, property_id: int, db) -> Dict[str, float]:
        """Get market trend contribution"""
        return {
            "suburb_growth": 0.35,
            "regional_trends": 0.25,
            "demographics": 0.20,
            "pois_accessibility": 0.20,
        }

    async def get_shap_plot(self, property_id: int, db) -> str:
        """Generate SHAP force plot HTML"""
        # Mock: return placeholder HTML
        return f"<html><body>SHAP plot for property {property_id}</body></html>"

    async def get_gradcam_heatmap(self, property_id: int, db) -> str:
        """Generate Grad-CAM heatmap"""
        return f"/gradcam/property_{property_id}.png"

    async def get_text_attention(self, property_id: int, db) -> List[Dict[str, Any]]:
        """Get text attention weights"""
        return await self._get_text_attention(property_id, db)
