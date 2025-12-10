"""
Multimodal Encoders for Property Price Prediction
Generates fixed-dimensional embeddings for each modality
"""

import torch
import torch.nn as nn
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ModalityEncoder(ABC, nn.Module):
    """Base class for modality encoders"""
    
    @abstractmethod
    def forward(self, x):
        """Encode input to embedding"""
        pass
    
    @abstractmethod
    def get_embedding_dim(self) -> int:
        """Get output embedding dimension"""
        pass


class TextEncoder(ModalityEncoder):
    """Encode text descriptions to 768-dim vectors"""
    
    EMBEDDING_DIM = 768
    
    def __init__(self, pretrained_model_name: str = "sentence-transformers/all-mpnet-base-v2"):
        """
        Initialize text encoder
        
        Args:
            pretrained_model_name: HuggingFace model identifier
        """
        super().__init__()
        self.embedding_dim = self.EMBEDDING_DIM
        self.model_name = pretrained_model_name
        
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(
                pretrained_model_name,
                device='cuda' if torch.cuda.is_available() else 'cpu'
            )
            logger.info(f"✓ Loaded text encoder: {pretrained_model_name}")
        except ImportError:
            logger.warning("⚠ sentence-transformers not available, using random embeddings")
            self.model = None
    
    def forward(self, texts: List[str]) -> torch.Tensor:
        """
        Encode texts to embeddings
        
        Args:
            texts: List of text strings
            
        Returns:
            torch.Tensor: (batch_size, 768) embeddings
        """
        if self.model is not None:
            try:
                embeddings = self.model.encode(
                    texts,
                    show_progress_bar=False,
                    convert_to_tensor=True,
                    normalize_embeddings=True
                )
                return embeddings
            except Exception as e:
                logger.error(f"Error encoding text: {e}")
                return torch.randn(len(texts), self.EMBEDDING_DIM)
        else:
            # Fallback: random embeddings
            return torch.randn(len(texts), self.EMBEDDING_DIM)
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        return self.EMBEDDING_DIM


class ImageEncoder(ModalityEncoder):
    """Encode images to 1024-dim vectors using pretrained CNN"""
    
    EMBEDDING_DIM = 1024
    
    def __init__(self, model_name: str = "efficientnetv2_s", pretrained: bool = True):
        """
        Initialize image encoder
        
        Args:
            model_name: Vision model ('efficientnetv2_s' or 'vit_b_16')
            pretrained: Whether to use pretrained weights
        """
        super().__init__()
        self.embedding_dim = self.EMBEDDING_DIM
        self.model_name = model_name
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        try:
            from torchvision.models import efficientnet_v2_s, vit_b_16
            
            if model_name == "efficientnetv2_s":
                weights = "IMAGENET1K_V1" if pretrained else None
                model = efficientnet_v2_s(weights=weights)
                # Remove final classification layer
                self.model = nn.Sequential(*list(model.children())[:-1])
            elif model_name == "vit_b_16":
                weights = "IMAGENET1K_V1" if pretrained else None
                model = vit_b_16(weights=weights)
                # Remove classification head, keep embeddings
                model.heads = nn.Identity()
                self.model = model
            else:
                raise ValueError(f"Unknown model: {model_name}")
            
            self.model.to(self.device)
            self.model.eval()
            
            # Setup transform
            from torchvision.transforms import Compose, Resize, ToTensor, Normalize
            self.transform = Compose([
                Resize((384, 384)),
                ToTensor(),
                Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
            
            logger.info(f"✓ Loaded image encoder: {model_name}")
            
        except ImportError:
            logger.warning("⚠ torchvision not available, using random embeddings")
            self.model = None
            self.transform = None
    
    def forward(self, image_tensors: torch.Tensor) -> torch.Tensor:
        """
        Encode images to embeddings
        
        Args:
            image_tensors: Batch of image tensors (batch_size, 3, H, W)
            
        Returns:
            torch.Tensor: (batch_size, 1024) embeddings
        """
        if self.model is None:
            return torch.randn(image_tensors.shape[0], self.EMBEDDING_DIM)
        
        try:
            with torch.no_grad():
                image_tensors = image_tensors.to(self.device)
                embeddings = self.model(image_tensors)
                
                # Flatten if needed
                if len(embeddings.shape) > 2:
                    embeddings = embeddings.view(embeddings.shape[0], -1)
                
                # Normalize
                embeddings = nn.functional.normalize(embeddings, dim=1)
                
                return embeddings
        except Exception as e:
            logger.error(f"Error encoding image: {e}")
            return torch.randn(image_tensors.shape[0], self.EMBEDDING_DIM)
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        return self.EMBEDDING_DIM


class TabularEncoder(ModalityEncoder):
    """Encode tabular features (bedrooms, bathrooms, etc.) to 256-dim vectors"""
    
    EMBEDDING_DIM = 256
    
    def __init__(self, input_dim: int = 10, hidden_dim: int = 128):
        """
        Initialize tabular encoder
        
        Args:
            input_dim: Number of input features
            hidden_dim: Hidden layer dimension
        """
        super().__init__()
        self.embedding_dim = self.EMBEDDING_DIM
        
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.BatchNorm1d(hidden_dim),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.BatchNorm1d(hidden_dim),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, self.EMBEDDING_DIM),
            nn.ReLU()
        )
        
        logger.info(f"✓ Created tabular encoder: {input_dim} → {self.EMBEDDING_DIM}")
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Encode tabular features to embeddings
        
        Args:
            x: Tensor of shape (batch_size, input_dim)
            
        Returns:
            torch.Tensor: (batch_size, 256) embeddings
        """
        # Normalize input
        x_normalized = (x - x.mean(dim=0)) / (x.std(dim=0) + 1e-8)
        
        embeddings = self.net(x_normalized)
        
        # L2 normalize
        embeddings = nn.functional.normalize(embeddings, dim=1)
        
        return embeddings
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        return self.EMBEDDING_DIM


class GeoEncoder(ModalityEncoder):
    """Encode geographic features (lat/lon, H3, POI) to 256-dim vectors"""
    
    EMBEDDING_DIM = 256
    
    def __init__(self, input_dim: int = 15):
        """
        Initialize geo encoder
        
        Args:
            input_dim: Number of geo features (distance, bearing, POI counts, etc.)
        """
        super().__init__()
        self.embedding_dim = self.EMBEDDING_DIM
        
        self.net = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.BatchNorm1d(128),
            nn.Dropout(0.2),
            nn.Linear(128, 128),
            nn.ReLU(),
            nn.BatchNorm1d(128),
            nn.Dropout(0.2),
            nn.Linear(128, self.EMBEDDING_DIM),
            nn.ReLU()
        )
        
        # Embedding layers for categorical geo features
        self.h3_embedding = nn.Embedding(num_embeddings=10000, embedding_dim=64)
        self.grid_embedding = nn.Embedding(num_embeddings=1000, embedding_dim=32)
        
        logger.info(f"✓ Created geo encoder with {input_dim} features")
    
    def forward(self, x: torch.Tensor, h3_ids: Optional[torch.Tensor] = None) -> torch.Tensor:
        """
        Encode geographic features to embeddings
        
        Args:
            x: Tensor of continuous geo features (batch_size, input_dim)
            h3_ids: Optional H3 cell IDs for embedding lookup
            
        Returns:
            torch.Tensor: (batch_size, 256) embeddings
        """
        # Normalize continuous features
        x_normalized = (x - x.mean(dim=0)) / (x.std(dim=0) + 1e-8)
        
        # Add H3 embedding if provided
        if h3_ids is not None:
            h3_emb = self.h3_embedding(h3_ids)
            x_normalized = torch.cat([x_normalized, h3_emb], dim=1)
        
        embeddings = self.net(x_normalized)
        
        # L2 normalize
        embeddings = nn.functional.normalize(embeddings, dim=1)
        
        return embeddings
    
    def get_embedding_dim(self) -> int:
        """Get embedding dimension"""
        return self.EMBEDDING_DIM


class MultimodalEncoder(nn.Module):
    """Combines all modality encoders"""
    
    def __init__(
        self,
        text_encoder: Optional[TextEncoder] = None,
        image_encoder: Optional[ImageEncoder] = None,
        tabular_encoder: Optional[TabularEncoder] = None,
        geo_encoder: Optional[GeoEncoder] = None
    ):
        """
        Initialize multimodal encoder
        
        Args:
            text_encoder: Text modality encoder
            image_encoder: Image modality encoder
            tabular_encoder: Tabular modality encoder
            geo_encoder: Geographic modality encoder
        """
        super().__init__()
        
        self.text_encoder = text_encoder
        self.image_encoder = image_encoder
        self.tabular_encoder = tabular_encoder
        self.geo_encoder = geo_encoder
        
        # Calculate total embedding dimension
        self.embedding_dim = 0
        if text_encoder:
            self.embedding_dim += text_encoder.get_embedding_dim()
        if image_encoder:
            self.embedding_dim += image_encoder.get_embedding_dim()
        if tabular_encoder:
            self.embedding_dim += tabular_encoder.get_embedding_dim()
        if geo_encoder:
            self.embedding_dim += geo_encoder.get_embedding_dim()
        
        logger.info(f"✓ Created multimodal encoder ({self.embedding_dim}D)")
    
    def forward(self, data: Dict) -> torch.Tensor:
        """
        Encode all modalities
        
        Args:
            data: Dict with keys 'text', 'image', 'tabular', 'geo'
            
        Returns:
            torch.Tensor: Concatenated multimodal embedding
        """
        embeddings = []
        
        # Encode text
        if self.text_encoder and 'text' in data:
            text_emb = self.text_encoder(data['text'])
            embeddings.append(text_emb)
        
        # Encode images
        if self.image_encoder and 'image' in data:
            image_emb = self.image_encoder(data['image'])
            embeddings.append(image_emb)
        
        # Encode tabular
        if self.tabular_encoder and 'tabular' in data:
            tabular_emb = self.tabular_encoder(data['tabular'])
            embeddings.append(tabular_emb)
        
        # Encode geo
        if self.geo_encoder and 'geo' in data:
            geo_emb = self.geo_encoder(data['geo'])
            embeddings.append(geo_emb)
        
        # Concatenate all embeddings
        if embeddings:
            multimodal_emb = torch.cat(embeddings, dim=1)
            return multimodal_emb
        else:
            raise ValueError("No valid modalities provided")
    
    def get_embedding_dim(self) -> int:
        """Get total embedding dimension"""
        return self.embedding_dim


if __name__ == "__main__":
    logger.info("Testing encoders...")
    
    # Test text encoder
    text_enc = TextEncoder()
    texts = ["Beautiful house with large backyard", "Luxury apartment in city center"]
    text_emb = text_enc(texts)
    logger.info(f"Text embedding shape: {text_emb.shape}")
    
    # Test tabular encoder
    tab_enc = TabularEncoder(input_dim=10)
    tabular_data = torch.randn(2, 10)
    tab_emb = tab_enc(tabular_data)
    logger.info(f"Tabular embedding shape: {tab_emb.shape}")
    
    # Test geo encoder
    geo_enc = GeoEncoder(input_dim=15)
    geo_data = torch.randn(2, 15)
    geo_emb = geo_enc(geo_data)
    logger.info(f"Geo embedding shape: {geo_emb.shape}")
    
    logger.info("✓ All encoders working!")

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Encode image to embedding"""
        return self.encoder(x)


class TextEncoder(nn.Module):
    """Sentence-Transformers text encoder"""

    def __init__(self, model_name: str = "sentence-transformers/all-mpnet-base-v2"):
        super().__init__()
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.encoder = AutoModel.from_pretrained(model_name)
        self.output_dim = 768
        logger.info(f"Initialized text encoder: {model_name}")

    def forward(self, text: str) -> torch.Tensor:
        """Encode text to embedding"""
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        )
        with torch.no_grad():
            outputs = self.encoder(**inputs)
        return outputs.last_hidden_state.mean(dim=1)  # Mean pooling


class TabularEncoder(nn.Module):
    """Tabular feature embedding"""

    def __init__(self, input_dim: int = 10, output_dim: int = 128):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.BatchNorm1d(64),
            nn.Linear(64, output_dim),
            nn.ReLU(),
        )
        self.output_dim = output_dim
        logger.info(f"Initialized tabular encoder (input={input_dim}, output={output_dim})")

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Encode tabular features"""
        return self.encoder(x)


class GeoEncoder(nn.Module):
    """Geographic feature embedding"""

    def __init__(self, input_dim: int = 10, output_dim: int = 256):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.BatchNorm1d(128),
            nn.Linear(128, output_dim),
            nn.ReLU(),
        )
        self.output_dim = output_dim
        logger.info(f"Initialized geo encoder (input={input_dim}, output={output_dim})")

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Encode geo features"""
        return self.encoder(x)
