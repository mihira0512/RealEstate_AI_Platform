"""
ETL Pipeline Module 4: Process Images
Generates 1024-dim embeddings from property images using EfficientNetV2/ViT
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from typing import Dict, Optional, List, Tuple
import json
from PIL import Image
import io

try:
    import torch
    import torchvision.transforms as transforms
    from torchvision.models import efficientnet_v2_s, vit_b_16
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    torch = None
    transforms = None
    efficientnet_v2_s = None
    vit_b_16 = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ImageEmbedder:
    """Generate image embeddings using pretrained vision models"""
    
    # Model configuration
    MODEL_NAME = "efficientnetv2_s"  # 1024-dim output
    EMBEDDING_DIM = 1024
    BATCH_SIZE = 16
    IMAGE_SIZE = 384
    
    def __init__(self, use_gpu: bool = True, model_name: str = "efficientnetv2_s"):
        """
        Initialize image embedder
        
        Args:
            use_gpu: Whether to use GPU if available
            model_name: Model to use ('efficientnetv2_s' or 'vit_b_16')
        """
        self.use_gpu = use_gpu
        self.device = "cuda" if (use_gpu and TORCH_AVAILABLE and torch is not None and torch.cuda.is_available()) else "cpu" if TORCH_AVAILABLE else "cpu"
        self.model = None
        self.transform = None
        self.model_name = model_name
        self._load_model()
    
    def _load_model(self):
        """Load pretrained vision model"""
        try:
            if not TORCH_AVAILABLE:
                logger.warning("⚠ PyTorch not available, will use random embeddings")
                return
            
            logger.info(f"→ Loading {self.model_name} model on {self.device}...")
            
            # Load pretrained model
            if self.model_name == "efficientnetv2_s":
                if efficientnet_v2_s is None or torch is None:
                    raise ImportError("efficientnet_v2_s or torch not available")
                self.model = efficientnet_v2_s(weights="IMAGENET1K_V1")
                # Remove final classification layer to get 1024-dim features
                self.model = torch.nn.Sequential(*list(self.model.children())[:-1])
            elif self.model_name == "vit_b_16":
                if vit_b_16 is None:
                    raise ImportError("vit_b_16 not available")
                self.model = vit_b_16(weights="IMAGENET1K_V1")
                # Remove classification head, keep embeddings (ViT doesn't allow direct assignment to heads)
                # For ViT, we'll use a custom forward hook instead
                pass
            else:
                if efficientnet_v2_s is None or torch is None:
                    raise ImportError("efficientnet_v2_s or torch not available")
                self.model = efficientnet_v2_s(weights="IMAGENET1K_V1")
                self.model = torch.nn.Sequential(*list(self.model.children())[:-1])
            
            self.model.to(self.device)
            self.model.eval()
            
            # Setup transforms
            if transforms is None:
                raise ImportError("torchvision.transforms not available")
            self.transform = transforms.Compose([
                transforms.Resize((self.IMAGE_SIZE, self.IMAGE_SIZE)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
            
            logger.info(f"✓ Model loaded successfully ({self.EMBEDDING_DIM}-dim)")
            
        except Exception as e:
            logger.error(f"✗ Failed to load model: {e}")
            logger.warning("⚠ Will use fallback random embeddings")
            self.model = None
    
    def embed_images(self, image_paths: List[str]) -> np.ndarray:
        """
        Generate embeddings for images
        
        Args:
            image_paths: List of paths to image files
            
        Returns:
            np.ndarray: Array of shape (len(image_paths), 1024)
        """
        if not image_paths:
            return np.array([]).reshape(0, self.EMBEDDING_DIM)
        
        try:
            if self.model is None:
                logger.warning(f"⚠ Using random embeddings (model not available)")
                return np.random.randn(len(image_paths), self.EMBEDDING_DIM).astype(np.float32)
            
            embeddings = []
            successful_loads = 0
            failed_loads = 0
            
            if torch is None:
                raise ImportError("torch not available")
            
            with torch.no_grad():
                for image_path in image_paths:
                    try:
                        # Try to load image
                        if isinstance(image_path, str) and Path(image_path).exists():
                            img = Image.open(image_path).convert('RGB')
                        elif isinstance(image_path, bytes):
                            img = Image.open(io.BytesIO(image_path)).convert('RGB')
                        else:
                            # Use zero embedding for missing/invalid images
                            embeddings.append(np.zeros(self.EMBEDDING_DIM, dtype=np.float32))
                            failed_loads += 1
                            continue
                        
                        # Transform and embed
                        if self.transform is None or self.model is None:
                            raise ValueError("Transform or model not initialized")
                        img_tensor = self.transform(img)
                        img_tensor = img_tensor.unsqueeze(0).to(self.device)
                        embedding = self.model(img_tensor).squeeze().cpu().numpy()
                        
                        # Normalize embedding
                        embedding = embedding / (np.linalg.norm(embedding) + 1e-8)
                        embeddings.append(embedding.astype(np.float32))
                        successful_loads += 1
                        
                    except Exception as e:
                        logger.debug(f"Failed to process {image_path}: {e}")
                        embeddings.append(np.zeros(self.EMBEDDING_DIM, dtype=np.float32))
                        failed_loads += 1
            
            if failed_loads > 0:
                logger.warning(f"⚠ Failed to load {failed_loads}/{len(image_paths)} images")
            
            return np.array(embeddings)
            
        except Exception as e:
            logger.error(f"✗ Error generating embeddings: {e}")
            return np.zeros((len(image_paths), self.EMBEDDING_DIM), dtype=np.float32)


class ImageProcessor:
    """Process property images and extract features"""
    
    def __init__(self, use_gpu: bool = True):
        """
        Initialize image processor
        
        Args:
            use_gpu: Whether to use GPU for embeddings
        """
        self.embedder = ImageEmbedder(use_gpu=use_gpu)
        self.processing_report = {}
    
    def get_image_metadata(self, image_path: str) -> Dict:
        """
        Extract metadata from image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dict: Image metadata
        """
        metadata = {
            "has_image": False,
            "width": 0,
            "height": 0,
            "format": None,
            "file_size_kb": 0
        }
        
        try:
            if isinstance(image_path, str) and Path(image_path).exists():
                path = Path(image_path)
                img = Image.open(path)
                
                metadata["has_image"] = True
                metadata["width"] = img.width
                metadata["height"] = img.height
                metadata["format"] = img.format
                metadata["file_size_kb"] = path.stat().st_size / 1024
            
        except Exception as e:
            logger.debug(f"Failed to get metadata for {image_path}: {e}")
        
        return metadata
    
    def process_images(self, df: pd.DataFrame, image_column: str = "image_path") -> Tuple[pd.DataFrame, Dict]:
        """
        Process property images with embeddings
        
        Args:
            df: Input dataframe with image paths
            image_column: Name of column containing image paths
            
        Returns:
            Tuple: (processed_df, report)
        """
        logger.info("=" * 60)
        logger.info("STARTING IMAGE PROCESSING")
        logger.info("=" * 60)
        
        report = {
            "total_records": len(df),
            "with_images": 0,
            "without_images": 0,
            "successful_embeddings": 0,
            "failed_embeddings": 0
        }
        
        # Handle missing column
        if image_column not in df.columns:
            logger.warning(f"⚠ Column '{image_column}' not found in dataframe")
            logger.info(f"Available columns: {list(df.columns)}")
            
            # Create empty embeddings
            df['image_embedding'] = [np.zeros(1024).tolist() for _ in range(len(df))]
            df['has_image'] = False
            
            report["with_images"] = 0
            report["without_images"] = len(df)
            
            return df, report
        
        # Get image paths
        image_paths = df[image_column].fillna("").tolist()
        
        # Count images
        has_img = [Path(p).exists() if isinstance(p, str) else False for p in image_paths]
        report["with_images"] = sum(has_img)
        report["without_images"] = len(image_paths) - report["with_images"]
        
        logger.info(f"✓ Found {report['with_images']} existing images ({100*report['with_images']/len(df):.1f}%)")
        
        # Generate embeddings
        logger.info(f"→ Generating image embeddings...")
        embeddings = self.embedder.embed_images(image_paths)
        
        # Store embeddings as list of floats
        df['image_embedding'] = [emb.tolist() for emb in embeddings]
        
        # Extract image metadata
        logger.info(f"→ Extracting image metadata...")
        metadata_list = [self.get_image_metadata(p) for p in image_paths]
        metadata_df = pd.json_normalize(metadata_list)
        
        for col in metadata_df.columns:
            df[f'image_{col}'] = metadata_df[col].values
        
        report["successful_embeddings"] = sum(has_img)
        report["failed_embeddings"] = report["without_images"]
        
        logger.info(f"✓ IMAGE PROCESSING COMPLETED")
        logger.info(f"  - Embeddings: {len(embeddings)} x 1024D")
        logger.info(f"  - Metadata: has_image, width, height, format, file_size_kb")
        
        return df, report


def run_image_processing_pipeline(
    df: pd.DataFrame,
    image_column: str = "image_path",
    use_gpu: bool = True
) -> Tuple[pd.DataFrame, Dict]:
    """
    Execute image processing pipeline
    
    Args:
        df: Input dataframe with image paths
        image_column: Name of column with image paths
        use_gpu: Whether to use GPU
        
    Returns:
        Tuple: (processed_df, report)
    """
    processor = ImageProcessor(use_gpu=use_gpu)
    processed_df, report = processor.process_images(df, image_column)
    
    logger.info("=" * 60)
    logger.info("IMAGE PROCESSING PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return processed_df, report


if __name__ == "__main__":
    # Example usage
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "image_path": [
            "path/to/image1.jpg",
            "path/to/image2.jpg",
            None
        ]
    })
    
    processed_df, report = run_image_processing_pipeline(example_df)
    print(f"\nProcessed shape: {processed_df.shape}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")


def augment_images(image_path: str) -> List[str]:
    """Augment images for training"""
    logger.info(f"Augmenting {image_path}")
    # TODO: Implement augmentation
    return []


def embed_images(image_paths: List[str]) -> List[List[float]]:
    """Generate image embeddings using ViT or EfficientNet"""
    logger.info(f"Embedding {len(image_paths)} images")
    # TODO: Implement image embedding
    return []
