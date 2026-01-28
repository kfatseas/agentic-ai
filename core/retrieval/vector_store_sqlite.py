"""SQLite vector store for embeddings."""

import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple
from uuid import UUID

import numpy as np
from numpy.typing import NDArray

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class VectorStore:
    """SQLite-based vector store."""

    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize vector store.

        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path or (settings.indexes_dir / "vectors.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_db()

    def _initialize_db(self):
        """Create vector table if not exists."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vectors (
                chunk_id TEXT PRIMARY KEY,
                embedding BLOB NOT NULL,
                dimension INTEGER NOT NULL
            )
        """)

        conn.commit()
        conn.close()
        logger.info(f"Vector store initialized at {self.db_path}")

    def add_embedding(self, chunk_id: UUID, embedding: NDArray[np.float32]):
        """
        Add embedding to store.

        Args:
            chunk_id: Chunk UUID
            embedding: Embedding vector
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        # Convert embedding to bytes
        embedding_bytes = embedding.tobytes()

        cursor.execute(
            """
            INSERT OR REPLACE INTO vectors (chunk_id, embedding, dimension)
            VALUES (?, ?, ?)
            """,
            (str(chunk_id), embedding_bytes, len(embedding)),
        )

        conn.commit()
        conn.close()

    def add_embeddings_batch(self, chunk_ids: List[UUID], embeddings: NDArray[np.float32]):
        """
        Add multiple embeddings efficiently.

        Args:
            chunk_ids: List of chunk UUIDs
            embeddings: Array of embeddings
        """
        if len(chunk_ids) != len(embeddings):
            raise ValueError("chunk_ids and embeddings must have same length")

        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        data = [
            (str(chunk_id), emb.tobytes(), len(emb))
            for chunk_id, emb in zip(chunk_ids, embeddings)
        ]

        cursor.executemany(
            """
            INSERT OR REPLACE INTO vectors (chunk_id, embedding, dimension)
            VALUES (?, ?, ?)
            """,
            data,
        )

        conn.commit()
        conn.close()
        logger.info(f"Added {len(chunk_ids)} embeddings to vector store")

    def get_embedding(self, chunk_id: UUID) -> Optional[NDArray[np.float32]]:
        """
        Get embedding by chunk ID.

        Args:
            chunk_id: Chunk UUID

        Returns:
            Embedding vector or None
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        cursor.execute(
            "SELECT embedding, dimension FROM vectors WHERE chunk_id = ?",
            (str(chunk_id),),
        )

        row = cursor.fetchone()
        conn.close()

        if row is None:
            return None

        embedding_bytes, dimension = row
        return np.frombuffer(embedding_bytes, dtype=np.float32)

    def search(
        self,
        query_embedding: NDArray[np.float32],
        top_k: int = 10,
        chunk_ids: Optional[List[UUID]] = None,
    ) -> List[Tuple[UUID, float]]:
        """
        Search for similar embeddings.

        Note: This is a brute-force search. For production with large datasets,
        consider using FAISS, Qdrant, or sqlite-vec extension.

        Args:
            query_embedding: Query embedding
            top_k: Number of results
            chunk_ids: Optional filter to specific chunk IDs

        Returns:
            List of (chunk_id, similarity_score) tuples
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        if chunk_ids:
            placeholders = ",".join(["?" for _ in chunk_ids])
            cursor.execute(
                f"""
                SELECT chunk_id, embedding, dimension
                FROM vectors
                WHERE chunk_id IN ({placeholders})
                """,
                [str(cid) for cid in chunk_ids],
            )
        else:
            cursor.execute("SELECT chunk_id, embedding, dimension FROM vectors")

        results = []
        for row in cursor.fetchall():
            chunk_id_str, embedding_bytes, dimension = row
            embedding = np.frombuffer(embedding_bytes, dtype=np.float32)

            # Cosine similarity
            similarity = self._cosine_similarity(query_embedding, embedding)
            results.append((UUID(chunk_id_str), similarity))

        conn.close()

        # Sort by similarity and return top K
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def _cosine_similarity(
        self, vec1: NDArray[np.float32], vec2: NDArray[np.float32]
    ) -> float:
        """Compute cosine similarity."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def delete_by_chunk_id(self, chunk_id: UUID):
        """Delete embedding by chunk ID."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        cursor.execute("DELETE FROM vectors WHERE chunk_id = ?", (str(chunk_id),))

        conn.commit()
        conn.close()

    def delete_by_chunk_ids(self, chunk_ids: List[UUID]):
        """Delete multiple embeddings."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        placeholders = ",".join(["?" for _ in chunk_ids])
        cursor.execute(
            f"DELETE FROM vectors WHERE chunk_id IN ({placeholders})",
            [str(cid) for cid in chunk_ids],
        )

        conn.commit()
        conn.close()
        logger.info(f"Deleted {len(chunk_ids)} embeddings from vector store")

    def count(self) -> int:
        """Get total number of embeddings."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM vectors")
        count = cursor.fetchone()[0]

        conn.close()
        return count
