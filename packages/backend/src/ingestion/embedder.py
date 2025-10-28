"""
Document Chunking and Embedding Generation Module

This module handles:
1. Chunking documents into appropriate sizes with overlap
2. Generating vector embeddings using OpenAI API
3. Tracking metadata for each chunk
4. Batch processing with error handling and retry logic
"""

import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional, Generator
import tiktoken
from openai import OpenAI, OpenAIError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Represents a chunk of a document with metadata"""

    text: str
    chunk_index: int
    source_file: str
    document_type: str  # 'billing', 'technical', 'policy'
    agent_domain: str  # 'billing', 'technical', 'policy'
    token_count: int
    metadata: Dict[str, Any]


@dataclass
class EmbeddedChunk:
    """Represents a chunk with its vector embedding"""

    chunk: DocumentChunk
    embedding: List[float]
    embedding_model: str
    created_at: float


class DocumentChunker:
    """
    Handles chunking of documents into token-sized pieces with overlap.

    Target: 500-1000 tokens per chunk with ~100 token overlap
    """

    def __init__(
        self,
        target_tokens: int = 750,
        max_tokens: int = 1000,
        overlap_tokens: int = 100,
        encoding_name: str = "cl100k_base",
    ):
        """
        Initialize the document chunker.

        Args:
            target_tokens: Target number of tokens per chunk
            max_tokens: Maximum number of tokens per chunk
            overlap_tokens: Number of tokens to overlap between chunks
            encoding_name: Tiktoken encoding to use (cl100k_base for GPT-3.5/4)
        """
        self.target_tokens = target_tokens
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens
        self.encoding = tiktoken.get_encoding(encoding_name)

        logger.info(
            f"Initialized DocumentChunker: target={target_tokens}, "
            f"max={max_tokens}, overlap={overlap_tokens}"
        )

    def count_tokens(self, text: str) -> int:
        """Count the number of tokens in text"""
        return len(self.encoding.encode(text))

    def chunk_document(
        self,
        file_path: Path,
        document_type: str,
        agent_domain: str,
    ) -> List[DocumentChunk]:
        """
        Chunk a document into appropriately-sized pieces.

        Args:
            file_path: Path to the document file
            document_type: Type of document (e.g., 'pricing', 'api-auth')
            agent_domain: Agent domain ('billing', 'technical', 'policy')

        Returns:
            List of DocumentChunk objects
        """
        logger.info(f"Chunking document: {file_path}")

        # Read file content
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Failed to read {file_path}: {e}")
            raise

        # Split into paragraphs first (preserve semantic boundaries)
        paragraphs = self._split_into_paragraphs(content)

        # Build chunks
        chunks: List[DocumentChunk] = []
        current_chunk_text = ""
        current_tokens = 0
        chunk_index = 0

        for paragraph in paragraphs:
            paragraph_tokens = self.count_tokens(paragraph)

            # If single paragraph exceeds max tokens, split it
            if paragraph_tokens > self.max_tokens:
                # Save current chunk if it has content
                if current_chunk_text:
                    chunks.append(
                        self._create_chunk(
                            current_chunk_text,
                            chunk_index,
                            file_path,
                            document_type,
                            agent_domain,
                        )
                    )
                    chunk_index += 1
                    current_chunk_text = ""
                    current_tokens = 0

                # Split large paragraph into sentences
                for sentence_chunk in self._split_large_paragraph(paragraph):
                    chunks.append(
                        self._create_chunk(
                            sentence_chunk,
                            chunk_index,
                            file_path,
                            document_type,
                            agent_domain,
                        )
                    )
                    chunk_index += 1

            # If adding paragraph would exceed target, save current chunk
            elif current_tokens + paragraph_tokens > self.target_tokens:
                if current_chunk_text:
                    chunks.append(
                        self._create_chunk(
                            current_chunk_text,
                            chunk_index,
                            file_path,
                            document_type,
                            agent_domain,
                        )
                    )
                    chunk_index += 1

                # Start new chunk with overlap from previous chunk
                if chunks and self.overlap_tokens > 0:
                    # Get last N tokens from previous chunk for overlap
                    overlap_text = self._get_last_n_tokens(
                        current_chunk_text, self.overlap_tokens
                    )
                    current_chunk_text = overlap_text + "\n\n" + paragraph
                    current_tokens = self.count_tokens(current_chunk_text)
                else:
                    current_chunk_text = paragraph
                    current_tokens = paragraph_tokens

            # Add paragraph to current chunk
            else:
                if current_chunk_text:
                    current_chunk_text += "\n\n" + paragraph
                else:
                    current_chunk_text = paragraph
                current_tokens = self.count_tokens(current_chunk_text)

        # Add final chunk if there's remaining content
        if current_chunk_text:
            chunks.append(
                self._create_chunk(
                    current_chunk_text,
                    chunk_index,
                    file_path,
                    document_type,
                    agent_domain,
                )
            )

        logger.info(
            f"Created {len(chunks)} chunks from {file_path.name} "
            f"(avg {sum(c.token_count for c in chunks) // len(chunks) if chunks else 0} tokens/chunk)"
        )

        return chunks

    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs"""
        # Split on double newlines, filter empty
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        return paragraphs

    def _split_large_paragraph(self, paragraph: str) -> Generator[str, None, None]:
        """Split a large paragraph into sentence-based chunks"""
        sentences = paragraph.replace("? ", "?|").replace(". ", ".|").split("|")
        sentences = [s.strip() for s in sentences if s.strip()]

        current_chunk = ""
        current_tokens = 0

        for sentence in sentences:
            sentence_tokens = self.count_tokens(sentence)

            if current_tokens + sentence_tokens > self.target_tokens:
                if current_chunk:
                    yield current_chunk
                current_chunk = sentence
                current_tokens = sentence_tokens
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                current_tokens += sentence_tokens

        if current_chunk:
            yield current_chunk

    def _get_last_n_tokens(self, text: str, n_tokens: int) -> str:
        """Get the last N tokens from text for overlap"""
        tokens = self.encoding.encode(text)
        if len(tokens) <= n_tokens:
            return text

        overlap_tokens = tokens[-n_tokens:]
        return self.encoding.decode(overlap_tokens)

    def _create_chunk(
        self,
        text: str,
        chunk_index: int,
        file_path: Path,
        document_type: str,
        agent_domain: str,
    ) -> DocumentChunk:
        """Create a DocumentChunk with metadata"""
        return DocumentChunk(
            text=text,
            chunk_index=chunk_index,
            source_file=str(file_path),
            document_type=document_type,
            agent_domain=agent_domain,
            token_count=self.count_tokens(text),
            metadata={
                "filename": file_path.name,
                "file_size": file_path.stat().st_size if file_path.exists() else 0,
                "relative_path": str(file_path.relative_to(file_path.parent.parent)),
            },
        )


class EmbeddingGenerator:
    """
    Generates vector embeddings for document chunks using OpenAI API.

    Includes retry logic, batch processing, and progress tracking.
    """

    def __init__(
        self,
        api_key: str,
        model: str = "text-embedding-ada-002",
        batch_size: int = 100,
        max_retries: int = 3,
    ):
        """
        Initialize the embedding generator.

        Args:
            api_key: OpenAI API key
            model: Embedding model to use
            batch_size: Number of chunks to embed in each batch
            max_retries: Maximum number of retry attempts
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.batch_size = batch_size
        self.max_retries = max_retries

        logger.info(
            f"Initialized EmbeddingGenerator: model={model}, batch_size={batch_size}"
        )

    @retry(
        retry=retry_if_exception_type(OpenAIError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def _generate_embeddings_with_retry(
        self, texts: List[str]
    ) -> List[List[float]]:
        """
        Generate embeddings with automatic retry on failure.

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=texts,
            )

            embeddings = [item.embedding for item in response.data]

            return embeddings

        except OpenAIError as e:
            logger.warning(f"OpenAI API error (will retry): {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error generating embeddings: {e}")
            raise

    def generate_embeddings(
        self, chunks: List[DocumentChunk], show_progress: bool = True
    ) -> List[EmbeddedChunk]:
        """
        Generate embeddings for a list of document chunks.

        Args:
            chunks: List of DocumentChunk objects
            show_progress: Whether to log progress

        Returns:
            List of EmbeddedChunk objects with embeddings
        """
        logger.info(f"Generating embeddings for {len(chunks)} chunks")

        embedded_chunks: List[EmbeddedChunk] = []
        total_batches = (len(chunks) + self.batch_size - 1) // self.batch_size

        for batch_idx in range(0, len(chunks), self.batch_size):
            batch = chunks[batch_idx : batch_idx + self.batch_size]
            batch_num = batch_idx // self.batch_size + 1

            if show_progress:
                logger.info(
                    f"Processing batch {batch_num}/{total_batches} "
                    f"({len(batch)} chunks)"
                )

            # Extract texts from chunks
            texts = [chunk.text for chunk in batch]

            try:
                # Generate embeddings with retry logic
                embeddings = self._generate_embeddings_with_retry(texts)

                # Create EmbeddedChunk objects
                for chunk, embedding in zip(batch, embeddings):
                    embedded_chunks.append(
                        EmbeddedChunk(
                            chunk=chunk,
                            embedding=embedding,
                            embedding_model=self.model,
                            created_at=time.time(),
                        )
                    )

                if show_progress:
                    logger.info(
                        f"✓ Batch {batch_num}/{total_batches} completed "
                        f"({len(embedded_chunks)}/{len(chunks)} total)"
                    )

                # Small delay to avoid rate limiting
                time.sleep(0.1)

            except Exception as e:
                logger.error(
                    f"Failed to process batch {batch_num} after {self.max_retries} retries: {e}"
                )
                # Continue with next batch instead of failing entirely
                continue

        logger.info(
            f"Successfully generated {len(embedded_chunks)}/{len(chunks)} embeddings"
        )

        return embedded_chunks

    def generate_embedding_for_query(self, query: str) -> List[float]:
        """
        Generate embedding for a single query string.

        Args:
            query: Query text

        Returns:
            Embedding vector
        """
        try:
            embeddings = self._generate_embeddings_with_retry([query])
            return embeddings[0]
        except Exception as e:
            logger.error(f"Failed to generate query embedding: {e}")
            raise


def chunk_documents_from_directory(
    directory: Path,
    chunker: Optional[DocumentChunker] = None,
) -> Dict[str, List[DocumentChunk]]:
    """
    Chunk all markdown documents in a directory.

    Args:
        directory: Path to directory containing documents
        chunker: DocumentChunker instance (creates new one if None)

    Returns:
        Dictionary mapping agent domain to list of chunks
    """
    if chunker is None:
        chunker = DocumentChunker()

    # Determine agent domain from directory name
    domain_map = {
        "billing": "billing",
        "technical": "technical",
        "policy": "policy",
    }

    domain = None
    for key in domain_map:
        if key in str(directory).lower():
            domain = domain_map[key]
            break

    if domain is None:
        raise ValueError(f"Could not determine agent domain from path: {directory}")

    # Find all markdown files
    md_files = list(directory.glob("*.md"))
    logger.info(f"Found {len(md_files)} markdown files in {directory}")

    all_chunks: Dict[str, List[DocumentChunk]] = {domain: []}

    for md_file in md_files:
        # Extract document type from filename
        doc_type = md_file.stem  # filename without extension

        try:
            chunks = chunker.chunk_document(md_file, doc_type, domain)
            all_chunks[domain].extend(chunks)
        except Exception as e:
            logger.error(f"Failed to chunk {md_file}: {e}")
            continue

    return all_chunks

