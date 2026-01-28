"""Local embedding model using sentence-transformers."""

from typing import List, Optional

import numpy as np
from numpy.typing import NDArray

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class Embedder:
    """Local embedding model."""

    def __init__(
        self,
        model_name: Optional[str] = None,
        device: Optional[str] = None,
        batch_size: Optional[int] = None,
    ):
        """
        Initialize embedder.

        Args:
            model_name: sentence-transformers model name
            device: Device to use ('cpu' or 'cuda')
            batch_size: Batch size for encoding
        """
        self.model_name = model_name or settings.embedding_model
        self.device = device or settings.embedding_device
        self.batch_size = batch_size or settings.embedding_batch_size

        self._model = None
        self._initialize()

    def _initialize(self):
        """Initialize sentence-transformers model."""
        try:
            from sentence_transformers import SentenceTransformer

            logger.info(f"Loading embedding model: {self.model_name}")
            self._model = SentenceTransformer(self.model_name, device=self.device)
            logger.info(f"Embedding model loaded (dimension: {self.dimension})")
        except ImportError:
            logger.error("sentence-transformers not installed. Install with: pip install sentence-transformers")
            raise
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

    @property
    def dimension(self) -> int:
        """Get embedding dimension."""
        if not self._model:
            raise RuntimeError("Model not initialized")
        return self._model.get_sentence_embedding_dimension()

    def embed(self, text: str) -> NDArray[np.float32]:
        """
        Embed single text.

        Args:
            text: Input text

        Returns:
            Embedding vector
        """
        if not self._model:
            raise RuntimeError("Model not initialized")

        return self._model.encode(text, convert_to_numpy=True, show_progress_bar=False)

    def embed_batch(self, texts: List[str]) -> NDArray[np.float32]:
        """
        Embed batch of texts.

        Args:
            texts: List of input texts

        Returns:
            Array of embedding vectors
        """
        if not self._model:
            raise RuntimeError("Model not initialized")

        if not texts:
            return np.array([])

        return self._model.encode(
            texts,
            batch_size=self.batch_size,
            convert_to_numpy=True,
            show_progress_bar=len(texts) > 10,
        )

    def similarity(self, embedding1: NDArray[np.float32], embedding2: NDArray[np.float32]) -> float:
        """
        Compute cosine similarity between two embeddings.

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            Similarity score (0-1)
        """
        dot_product = np.dot(embedding1, embedding2)
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def most_similar(
        self,
        query_embedding: NDArray[np.float32],
        candidate_embeddings: NDArray[np.float32],
        top_k: int = 10,
    ) -> List[tuple[int, float]]:
        """
        Find most similar embeddings.

        Args:
            query_embedding: Query embedding
            candidate_embeddings: Array of candidate embeddings
            top_k: Number of results to return

        Returns:
            List of (index, similarity_score) tuples
        """
        if len(candidate_embeddings) == 0:
            return []

        # Compute similarities
        similarities = np.array(
            [self.similarity(query_embedding, cand) for cand in candidate_embeddings]
        )

        # Get top K indices
        top_indices = np.argsort(similarities)[::-1][:top_k]

        return [(int(idx), float(similarities[idx])) for idx in top_indices]


# Global embedder instance
_embedder: Optional[Embedder] = None


def get_embedder() -> Embedder:
    """Get or create global embedder instance."""
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder
