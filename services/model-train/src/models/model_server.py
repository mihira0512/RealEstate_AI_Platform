"""
Model Server for serving multimodal property price predictions
Handles inference pipeline with batch support and caching
"""

import torch
import torch.nn as nn
import logging
from typing import Dict, List, Optional, Tuple, Union
import numpy as np
from pathlib import Path
import json
from datetime import datetime
import pickle
from functools import lru_cache

logger = logging.getLogger(__name__)


class PredictionCache:
    """Simple LRU cache for predictions"""
    
    def __init__(self, max_size: int = 1000):
        """Initialize cache"""
        self.max_size = max_size
        self.cache: Dict[str, Tuple[Dict, float]] = {}
    
    def get(self, key: str) -> Optional[Dict]:
        """Get cached prediction if exists and not stale"""
        if key in self.cache:
            pred, timestamp = self.cache[key]
            # Cache valid for 1 hour
            if datetime.now().timestamp() - timestamp < 3600:
                logger.debug(f"Cache hit for {key}")
                return pred
            else:
                del self.cache[key]
        return None
    
    def set(self, key: str, value: Dict) -> None:
        """Cache a prediction"""
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            oldest_key = min(self.cache.keys(), 
                           key=lambda k: self.cache[k][1])
            del self.cache[oldest_key]
        
        self.cache[key] = (value, datetime.now().timestamp())
    
    def clear(self) -> None:
        """Clear cache"""
        self.cache.clear()


class ModelServer:
    """
    Server for managing model inference and predictions
    Supports batch processing, caching, and GPU acceleration
    """
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        device: str = 'cuda',
        enable_cache: bool = True,
        cache_size: int = 1000
    ):
        """
        Initialize model server
        
        Args:
            model_path: Path to saved model checkpoint
            device: Device to use ('cuda' or 'cpu')
            enable_cache: Enable prediction caching
            cache_size: Maximum cache size
        """
        self.device = device if torch.cuda.is_available() else 'cpu'
        self.model = None
        self.model_path = model_path
        self.enable_cache = enable_cache
        self.cache = PredictionCache(cache_size) if enable_cache else None
        self.model_info = {
            'loaded': False,
            'path': model_path,
            'device': self.device,
            'loaded_at': None,
            'inference_count': 0
        }
        
        # Load model if path provided
        if model_path:
            self.load_model(model_path)
    
    def load_model(self, model_path: str) -> bool:
        """
        Load model from checkpoint
        
        Args:
            model_path: Path to model checkpoint
            
        Returns:
            bool: Success status
        """
        try:
            path = Path(model_path)
            
            if not path.exists():
                logger.error(f"Model file not found: {model_path}")
                return False
            
            logger.info(f"Loading model from {model_path}...")
            
            # Load checkpoint
            checkpoint = torch.load(model_path, map_location=self.device)
            
            # Extract model state if it's a Lightning checkpoint
            if isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
                state_dict = checkpoint['state_dict']
                # Remove 'model.' prefix from Lightning checkpoints
                state_dict = {k.replace('model.', ''): v 
                            for k, v in state_dict.items()}
            else:
                state_dict = checkpoint
            
            # Import model class dynamically
            from services.model_train.src.models.fusion_model import MultimodalFusionModel
            
            # Initialize model with default params
            self.model = MultimodalFusionModel(
                embedding_dim=2304,
                num_heads=8,
                hidden_dim=512,
                learning_rate=1e-3
            )
            
            # Load weights
            self.model.load_state_dict(state_dict, strict=False)
            self.model.to(self.device)
            self.model.eval()
            
            self.model_path = model_path
            self.model_info['loaded'] = True
            self.model_info['loaded_at'] = datetime.now().isoformat()
            
            logger.info(f"✓ Model loaded successfully on {self.device}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False
    
    def predict(
        self,
        embeddings: Union[torch.Tensor, np.ndarray],
        batch_size: int = 32,
        use_cache: bool = True
    ) -> Dict[str, np.ndarray]:
        """
        Make predictions on embeddings
        
        Args:
            embeddings: Input embeddings (N, 2304) or single (2304,)
            batch_size: Batch size for processing
            use_cache: Use cache if available
            
        Returns:
            Dict with predictions for each head
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        # Convert to tensor
        if isinstance(embeddings, np.ndarray):
            if embeddings.ndim == 1:
                embeddings = embeddings.reshape(1, -1)
            embeddings = torch.from_numpy(embeddings).float()
        elif isinstance(embeddings, torch.Tensor):
            if embeddings.ndim == 1:
                embeddings = embeddings.unsqueeze(0)
        else:
            raise TypeError(f"Unsupported input type: {type(embeddings)}")
        
        # Check cache for single prediction
        if use_cache and self.cache and embeddings.shape[0] == 1:
            cache_key = f"{embeddings.sum().item():.6f}"
            cached = self.cache.get(cache_key)
            if cached:
                return cached
        
        # Move to device
        embeddings = embeddings.to(self.device)
        
        all_predictions = {
            'price': [],
            'growth': [],
            'risk': [],
            'liquidity': []
        }
        
        # Process in batches
        with torch.no_grad():
            for i in range(0, len(embeddings), batch_size):
                batch = embeddings[i:i + batch_size]
                
                # Get predictions
                preds = self.model(batch)
                
                # Store results
                for key in all_predictions:
                    all_predictions[key].append(preds[key].cpu().numpy())
        
        # Concatenate batches
        results = {
            k: np.concatenate(v) for k, v in all_predictions.items()
        }
        
        # Cache if single prediction
        if use_cache and self.cache and embeddings.shape[0] == 1:
            cache_key = f"{embeddings[0].sum().item():.6f}"
            self.cache.set(cache_key, results)
        
        self.model_info['inference_count'] += len(embeddings)
        
        return results
    
    def predict_single(self, embedding: Union[torch.Tensor, np.ndarray]) -> Dict[str, float]:
        """
        Predict for a single embedding
        
        Args:
            embedding: Single embedding (2304,)
            
        Returns:
            Dict with scalar predictions
        """
        predictions = self.predict(embedding, batch_size=1)
        
        return {
            'price': float(predictions['price'][0, 0]),
            'growth': float(predictions['growth'][0, 0]),
            'risk': float(predictions['risk'][0, 0]),
            'liquidity': float(predictions['liquidity'][0, 0])
        }
    
    def predict_batch(
        self,
        embeddings: Union[List[np.ndarray], torch.Tensor, np.ndarray],
        return_dict: bool = False
    ) -> Union[Dict[str, List[float]], Dict[str, np.ndarray]]:
        """
        Predict for multiple embeddings
        
        Args:
            embeddings: Batch of embeddings
            return_dict: Return as dict of lists or dict of arrays
            
        Returns:
            Dict with predictions
        """
        # Convert list to array
        if isinstance(embeddings, list):
            embeddings = np.array(embeddings)
        
        predictions = self.predict(embeddings)
        
        if return_dict:
            # Return as dict of lists
            return {
                k: v.flatten().tolist() for k, v in predictions.items()
            }
        
        return predictions
    
    def save_model(self, save_path: str) -> bool:
        """
        Save model checkpoint
        
        Args:
            save_path: Path to save checkpoint
            
        Returns:
            bool: Success status
        """
        try:
            if self.model is None:
                logger.warning("No model to save")
                return False
            
            logger.info(f"Saving model to {save_path}...")
            
            Path(save_path).parent.mkdir(parents=True, exist_ok=True)
            
            checkpoint = {
                'model_state_dict': self.model.state_dict(),
                'model_info': self.model_info,
                'saved_at': datetime.now().isoformat()
            }
            
            torch.save(checkpoint, save_path)
            logger.info(f"✓ Model saved to {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save model: {e}")
            return False
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        info = self.model_info.copy()
        info['inference_count'] = self.model_info['inference_count']
        if self.cache:
            info['cache_size'] = len(self.cache.cache)
        return info
    
    def clear_cache(self) -> None:
        """Clear prediction cache"""
        if self.cache:
            self.cache.clear()
            logger.info("Cache cleared")
    
    def benchmark(self, num_samples: int = 100, embedding_dim: int = 2304) -> Dict:
        """
        Benchmark inference speed
        
        Args:
            num_samples: Number of samples to benchmark
            embedding_dim: Embedding dimension
            
        Returns:
            Dict with benchmark results
        """
        import time
        
        if self.model is None:
            raise RuntimeError("Model not loaded")
        
        logger.info(f"Benchmarking on {num_samples} samples...")
        
        # Create dummy data
        embeddings = torch.randn(num_samples, embedding_dim).to(self.device)
        
        # Warmup
        with torch.no_grad():
            self.model(embeddings[:1])
        
        # Benchmark
        torch.cuda.synchronize() if self.device == 'cuda' else None
        start = time.time()
        
        with torch.no_grad():
            self.model(embeddings)
        
        torch.cuda.synchronize() if self.device == 'cuda' else None
        elapsed = time.time() - start
        
        results = {
            'num_samples': num_samples,
            'total_time_sec': elapsed,
            'samples_per_sec': num_samples / elapsed,
            'ms_per_sample': (elapsed / num_samples) * 1000,
            'device': self.device
        }
        
        logger.info(f"✓ Benchmark: {results['samples_per_sec']:.1f} samples/sec")
        
        return results


if __name__ == "__main__":
    logger.basicConfig(level=logging.INFO)
    
    logger.info("Testing model server...")
    
    # Create server
    server = ModelServer(device='cpu', enable_cache=True)
    
    # Test single prediction
    embedding = torch.randn(2304)
    pred_single = server.predict_single(embedding)
    logger.info(f"✓ Single prediction: {pred_single}")
    
    # Test batch prediction
    embeddings = torch.randn(10, 2304)
    preds_batch = server.predict_batch(embeddings)
    logger.info(f"✓ Batch prediction shape: price={preds_batch['price'].shape}")
    
    # Test model info
    info = server.get_model_info()
    logger.info(f"✓ Model info: {info}")
    
    logger.info("✓ Model server working!")
