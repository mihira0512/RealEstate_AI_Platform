"""
ETL Pipeline Module 3: Process Text Descriptions
Generates 768-dim embeddings from property descriptions using Sentence-Transformers
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from typing import Dict, Optional, List, Tuple
import json
from tqdm import tqdm

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("sentence-transformers not available, will use fallback embeddings")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TextEmbedder:
    """Generate text embeddings using Sentence-Transformers"""
    
    # Model configuration
    MODEL_NAME = "all-mpnet-base-v2"  # 768-dim embeddings
    EMBEDDING_DIM = 768
    BATCH_SIZE = 32
    MAX_LENGTH = 512
    
    def __init__(self, use_gpu: bool = True):
        """
        Initialize text embedder
        
        Args:
            use_gpu: Whether to use GPU if available
        """
        self.use_gpu = use_gpu
        self.model = None
        self.device = "cuda" if use_gpu else "cpu"
        self._load_model()
    
    def _load_model(self):
        """Load Sentence-Transformers model"""
        try:
            if not SENTENCE_TRANSFORMERS_AVAILABLE:
                logger.warning("⚠ sentence-transformers not available, using random embeddings")
                return
            
            logger.info(f"→ Loading {self.MODEL_NAME} model on {self.device}...")
            self.model = SentenceTransformer(
                self.MODEL_NAME,
                device=self.device,
                cache_folder="models/sentence-transformers"
            )
            logger.info(f"✓ Model loaded successfully ({self.EMBEDDING_DIM}-dim)")
            
        except Exception as e:
            logger.error(f"✗ Failed to load model: {e}")
            logger.warning("⚠ Will use fallback random embeddings")
            self.model = None
    
    def embed_text(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            np.ndarray: Array of shape (len(texts), 768)
        """
        if not texts:
            return np.array([]).reshape(0, self.EMBEDDING_DIM)
        
        try:
            if self.model is not None:
                # Use actual Sentence-Transformers
                embeddings = self.model.encode(
                    texts,
                    batch_size=self.BATCH_SIZE,
                    show_progress_bar=False,
                    convert_to_numpy=True,
                    normalize_embeddings=True
                )
                return embeddings
            else:
                # Fallback: random embeddings (for testing)
                logger.warning(f"⚠ Using random embeddings (model not available)")
                return np.random.randn(len(texts), self.EMBEDDING_DIM).astype(np.float32)
                
        except Exception as e:
            logger.error(f"✗ Error generating embeddings: {e}")
            # Return zero embeddings on error
            return np.zeros((len(texts), self.EMBEDDING_DIM), dtype=np.float32)
    
    def embed_series(self, text_series: pd.Series, progress_bar: bool = True) -> np.ndarray:
        """
        Generate embeddings for a pandas Series
        
        Args:
            text_series: Pandas Series of texts
            progress_bar: Whether to show progress bar
            
        Returns:
            np.ndarray: Array of embeddings
        """
        # Replace NaN with empty string
        texts = text_series.fillna("").tolist()
        
        if progress_bar:
            logger.info(f"→ Generating embeddings for {len(texts)} texts...")
        
        embeddings = self.embed_text(texts)
        
        if progress_bar:
            logger.info(f"✓ Generated {len(embeddings)} embeddings")
        
        return embeddings


class TextProcessor:
    """Process text descriptions in property data"""
    
    def __init__(self, use_gpu: bool = True):
        """
        Initialize text processor
        
        Args:
            use_gpu: Whether to use GPU for embeddings
        """
        self.embedder = TextEmbedder(use_gpu=use_gpu)
        self.processing_report = {}
    
    def clean_text(self, text: str) -> str:
        """
        Clean text data
        
        Args:
            text: Raw text to clean
            
        Returns:
            str: Cleaned text
        """
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Remove special characters but keep alphanumeric, spaces, and punctuation
        text = ''.join(c if c.isalnum() or c.isspace() or c in '.,!?-' else ' ' for c in text)
        
        return text.strip()
    
    def extract_description_features(self, text: str) -> Dict:
        """
        Extract basic features from text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dict: Features like word count, char count, etc.
        """
        if not text:
            return {
                "word_count": 0,
                "char_count": 0,
                "sentence_count": 0,
                "has_description": False
            }
        
        words = text.split()
        sentences = text.split('.')
        
        return {
            "word_count": len(words),
            "char_count": len(text),
            "sentence_count": len([s for s in sentences if s.strip()]),
            "has_description": len(text) > 10
        }
    
    def process_descriptions(self, df: pd.DataFrame, description_column: str = "description") -> Tuple[pd.DataFrame, Dict]:
        """
        Process property descriptions with embeddings
        
        Args:
            df: Input dataframe with descriptions
            description_column: Name of column containing descriptions
            
        Returns:
            Tuple: (processed_df, report)
        """
        logger.info("=" * 60)
        logger.info("STARTING TEXT PROCESSING")
        logger.info("=" * 60)
        
        report = {
            "total_records": len(df),
            "with_descriptions": 0,
            "without_descriptions": 0,
            "embedding_generation_time": 0
        }
        
        # Handle missing column
        if description_column not in df.columns:
            logger.warning(f"⚠ Column '{description_column}' not found in dataframe")
            logger.info(f"Available columns: {list(df.columns)}")
            
            # Create empty embeddings
            df['text_embedding'] = [np.zeros(768) for _ in range(len(df))]
            df['word_count'] = 0
            df['has_description'] = False
            
            report["with_descriptions"] = 0
            report["without_descriptions"] = len(df)
            
            return df, report
        
        # Clean text
        logger.info(f"→ Cleaning {description_column}...")
        df['description_clean'] = df[description_column].apply(self.clean_text)
        
        # Count descriptions
        has_desc = df['description_clean'].str.len() > 0
        report["with_descriptions"] = has_desc.sum()
        report["without_descriptions"] = (~has_desc).sum()
        
        logger.info(f"✓ Found {report['with_descriptions']} descriptions ({100*report['with_descriptions']/len(df):.1f}%)")
        
        # Generate embeddings
        logger.info(f"→ Generating text embeddings...")
        embeddings = self.embedder.embed_series(df['description_clean'])
        
        # Store embeddings as list of floats (for JSON serialization)
        df['text_embedding'] = [emb.tolist() for emb in embeddings]
        
        # Extract text features
        logger.info(f"→ Extracting text features...")
        features = df['description_clean'].apply(self.extract_description_features)
        
        # Unpack feature dict into columns
        features_df = pd.json_normalize(features)
        for col in features_df.columns:
            df[f'description_{col}'] = features_df[col].values
        
        # Clean up
        df.drop('description_clean', axis=1, inplace=True)
        
        logger.info(f"✓ TEXT PROCESSING COMPLETED")
        logger.info(f"  - Embeddings: {len(embeddings)} x {len(embeddings[0]) if len(embeddings) > 0 else 0}D")
        logger.info(f"  - Features: word_count, char_count, sentence_count, has_description")
        
        return df, report


def run_text_processing_pipeline(
    df: pd.DataFrame,
    description_column: str = "description",
    use_gpu: bool = True
) -> Tuple[pd.DataFrame, Dict]:
    """
    Execute text processing pipeline
    
    Args:
        df: Input dataframe with descriptions
        description_column: Name of column with text descriptions
        use_gpu: Whether to use GPU
        
    Returns:
        Tuple: (processed_df, report)
    """
    processor = TextProcessor(use_gpu=use_gpu)
    processed_df, report = processor.process_descriptions(df, description_column)
    
    logger.info("=" * 60)
    logger.info("TEXT PROCESSING PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return processed_df, report


if __name__ == "__main__":
    # Example usage
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "description": [
            "Beautiful 3-bedroom house with large backyard",
            "Stunning waterfront property with panoramic views",
            None
        ]
    })
    
    processed_df, report = run_text_processing_pipeline(example_df)
    print(f"\nProcessed shape: {processed_df.shape}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")
