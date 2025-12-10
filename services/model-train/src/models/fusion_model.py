"""
Multimodal Fusion Model using PyTorch Lightning
Combines multimodal embeddings with attention-based fusion
"""

import torch
import torch.nn as nn
import pytorch_lightning as pl
from typing import Dict, Tuple, Optional, List
import logging
from torch.optim.lr_scheduler import ReduceLROnPlateau
import numpy as np

logger = logging.getLogger(__name__)


class MultiHeadFusionLayer(nn.Module):
    """Multi-head attention fusion of multimodal embeddings"""
    
    def __init__(self, embedding_dim: int = 2304, num_heads: int = 8, hidden_dim: int = 512):
        """
        Initialize fusion layer
        
        Args:
            embedding_dim: Total embedding dimension (text + image + tabular + geo)
            num_heads: Number of attention heads
            hidden_dim: Hidden dimension for feed-forward
        """
        super().__init__()
        self.embedding_dim = embedding_dim
        self.num_heads = num_heads
        self.head_dim = embedding_dim // num_heads
        
        assert embedding_dim % num_heads == 0, f"embedding_dim ({embedding_dim}) must be divisible by num_heads ({num_heads})"
        
        # Multi-head attention
        self.multi_head_attn = nn.MultiheadAttention(
            embed_dim=embedding_dim,
            num_heads=num_heads,
            batch_first=True,
            dropout=0.1
        )
        
        # Feed-forward network
        self.ffn = nn.Sequential(
            nn.Linear(embedding_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, embedding_dim),
            nn.Dropout(0.1)
        )
        
        # Layer normalization
        self.norm1 = nn.LayerNorm(embedding_dim)
        self.norm2 = nn.LayerNorm(embedding_dim)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Apply attention fusion
        
        Args:
            x: Input tensor (batch_size, 1, embedding_dim)
            
        Returns:
            torch.Tensor: Fused embedding (batch_size, 1, embedding_dim)
        """
        # Self-attention with residual
        attn_out, attn_weights = self.multi_head_attn(x, x, x)
        x = self.norm1(x + attn_out)
        
        # Feed-forward with residual
        ffn_out = self.ffn(x)
        x = self.norm2(x + ffn_out)
        
        return x


class RegressionHead(nn.Module):
    """Regression head for predicting property values"""
    
    def __init__(self, input_dim: int = 2304, hidden_dim: int = 512):
        """
        Initialize regression head
        
        Args:
            input_dim: Input embedding dimension
            hidden_dim: Hidden layer dimension
        """
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.BatchNorm1d(hidden_dim),
            nn.Dropout(0.3),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.BatchNorm1d(hidden_dim // 2),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim // 2, 1)
        )
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Predict value
        
        Args:
            x: Input tensor (batch_size, input_dim)
            
        Returns:
            torch.Tensor: Price predictions (batch_size, 1)
        """
        return self.net(x)


class MultimodalFusionModel(pl.LightningModule):
    """
    PyTorch Lightning module for multimodal property price prediction
    """
    
    def __init__(
        self,
        embedding_dim: int = 2304,
        num_heads: int = 8,
        hidden_dim: int = 512,
        learning_rate: float = 1e-3,
        num_regression_heads: int = 4
    ):
        """
        Initialize fusion model
        
        Args:
            embedding_dim: Total embedding dimension
            num_heads: Attention heads
            hidden_dim: Hidden layer dimension
            learning_rate: Learning rate
            num_regression_heads: Number of prediction heads (price, growth, risk, liquidity)
        """
        super().__init__()
        self.save_hyperparameters()
        
        self.embedding_dim = embedding_dim
        self.learning_rate = learning_rate
        
        # Fusion layer
        self.fusion = MultiHeadFusionLayer(embedding_dim, num_heads, hidden_dim)
        
        # Multiple regression heads
        self.price_head = RegressionHead(embedding_dim, hidden_dim)
        self.growth_head = RegressionHead(embedding_dim, hidden_dim)
        self.risk_head = RegressionHead(embedding_dim, hidden_dim)
        self.liquidity_head = RegressionHead(embedding_dim, hidden_dim)
        
        # Loss functions
        self.mse_loss = nn.MSELoss()
        self.mae_loss = nn.L1Loss()
    
    def forward(self, embeddings: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Forward pass
        
        Args:
            embeddings: Multimodal embeddings (batch_size, embedding_dim)
            
        Returns:
            Dict with predictions for each head
        """
        # Reshape for attention (batch_size, 1, embedding_dim)
        x = embeddings.unsqueeze(1)
        
        # Apply fusion
        fused = self.fusion(x)
        
        # Remove sequence dimension
        fused = fused.squeeze(1)
        
        # Generate predictions
        predictions = {
            'price': self.price_head(fused),
            'growth': self.growth_head(fused),
            'risk': self.risk_head(fused),
            'liquidity': self.liquidity_head(fused)
        }
        
        return predictions
    
    def training_step(self, batch: Tuple, batch_idx: int) -> torch.Tensor:
        """
        Training step
        
        Args:
            batch: Tuple of (embeddings, targets)
            batch_idx: Batch index
            
        Returns:
            torch.Tensor: Loss
        """
        embeddings, targets = batch
        
        # Forward pass
        predictions = self.forward(embeddings)
        
        # Calculate losses
        price_loss = self.mse_loss(predictions['price'], targets['price'])
        growth_loss = self.mse_loss(predictions['growth'], targets['growth'])
        risk_loss = self.mse_loss(predictions['risk'], targets['risk'])
        liquidity_loss = self.mse_loss(predictions['liquidity'], targets['liquidity'])
        
        # Weighted combination
        total_loss = (
            0.6 * price_loss +      # Price prediction most important
            0.2 * growth_loss +
            0.1 * risk_loss +
            0.1 * liquidity_loss
        )
        
        self.log('train_loss', total_loss, prog_bar=True)
        self.log('train_price_loss', price_loss)
        self.log('train_growth_loss', growth_loss)
        
        return total_loss
    
    def validation_step(self, batch: Tuple, batch_idx: int) -> torch.Tensor:
        """Validation step"""
        embeddings, targets = batch
        predictions = self.forward(embeddings)
        
        # Calculate metrics
        price_mae = self.mae_loss(predictions['price'], targets['price'])
        price_mse = self.mse_loss(predictions['price'], targets['price'])
        price_rmse = torch.sqrt(price_mse)
        
        self.log('val_price_mae', price_mae, prog_bar=True)
        self.log('val_price_rmse', price_rmse)
        
        return price_mae
    
    def test_step(self, batch: Tuple, batch_idx: int) -> Dict:
        """Test step"""
        embeddings, targets = batch
        predictions = self.forward(embeddings)
        
        # Calculate metrics
        price_mae = self.mae_loss(predictions['price'], targets['price']).item()
        price_mse = self.mse_loss(predictions['price'], targets['price']).item()
        price_rmse = np.sqrt(price_mse)
        
        # Calculate MAPE (Mean Absolute Percentage Error)
        mape = torch.mean(
            torch.abs((targets['price'] - predictions['price']) / targets['price'])
        ).item()
        
        self.log('test_price_mae', price_mae)
        self.log('test_price_rmse', price_rmse)
        self.log('test_price_mape', mape)
        
        return {
            'mae': price_mae,
            'rmse': price_rmse,
            'mape': mape
        }
    
    def configure_optimizers(self):
        """Configure optimizer and learning rate scheduler"""
        optimizer = torch.optim.Adam(
            self.parameters(),
            lr=self.learning_rate,
            weight_decay=1e-5
        )
        
        scheduler = ReduceLROnPlateau(
            optimizer,
            mode='min',
            factor=0.5,
            patience=5,
            verbose=True
        )
        
        return {
            'optimizer': optimizer,
            'lr_scheduler': {
                'scheduler': scheduler,
                'monitor': 'val_price_mae',
                'interval': 'epoch',
                'frequency': 1
            }
        }


class ModelTrainer:
    """Trainer for the multimodal fusion model"""
    
    def __init__(self, model: MultimodalFusionModel, device: str = 'cuda'):
        """
        Initialize trainer
        
        Args:
            model: Fusion model instance
            device: Device to use ('cuda' or 'cpu')
        """
        self.model = model
        self.device = device
        self.model.to(device)
    
    def train_epoch(
        self,
        train_loader,
        val_loader,
        epochs: int = 10,
        warmup_epochs: int = 2
    ) -> Dict[str, List[float]]:
        """
        Train the model
        
        Args:
            train_loader: Training dataloader
            val_loader: Validation dataloader
            epochs: Number of training epochs
            warmup_epochs: Number of warmup epochs
            
        Returns:
            Dict with training history
        """
        logger.info(f"Starting training for {epochs} epochs on {self.device}")
        
        trainer = pl.Trainer(
            max_epochs=epochs,
            accelerator=self.device if self.device == 'gpu' else 'cpu',
            devices=1,
            enable_progress_bar=True,
            log_every_n_steps=10
        )
        
        # Train
        trainer.fit(self.model, train_loader, val_loader)
        
        logger.info("✓ Training completed")
        
        return {
            'train_losses': trainer.logged_metrics,
            'val_losses': trainer.logged_metrics
        }
    
    def predict(self, embeddings: torch.Tensor) -> Dict[str, np.ndarray]:
        """
        Make predictions
        
        Args:
            embeddings: Multimodal embeddings (batch_size, embedding_dim)
            
        Returns:
            Dict with predictions
        """
        self.model.eval()
        
        with torch.no_grad():
            embeddings = embeddings.to(self.device)
            predictions = self.model(embeddings)
            
            # Convert to numpy
            results = {
                k: v.cpu().numpy() for k, v in predictions.items()
            }
        
        return results


if __name__ == "__main__":
    logger.info("Testing fusion model...")
    
    # Create model
    model = MultimodalFusionModel(
        embedding_dim=2304,
        num_heads=8,
        hidden_dim=512,
        learning_rate=1e-3
    )
    
    # Test forward pass
    batch_embeddings = torch.randn(4, 2304)
    predictions = model(batch_embeddings)
    
    logger.info(f"✓ Price predictions shape: {predictions['price'].shape}")
    logger.info(f"✓ Growth predictions shape: {predictions['growth'].shape}")
    logger.info(f"✓ All heads working!")
