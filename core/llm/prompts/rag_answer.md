"""RAG answer generation prompt with citations."""

Answer the following question using ONLY the provided context. You must cite sources.

Question: {query}

Context (from documents):
{context_chunks}

Instructions:
1. Answer the question based solely on the provided context
2. If the context doesn't contain enough information, say so explicitly
3. Cite sources using [Source: Document Title, Page X] format
4. Be precise and factual
5. Do not hallucinate or infer beyond what's stated
6. If multiple documents provide different information, note the discrepancy

Output JSON:
{{
  "answer": "Your answer here with inline [Source: ...] citations",
  "confidence": 0.85,
  "sources_used": [
    {{
      "document_id": "uuid",
      "document_title": "title",
      "page_range": "1-3",
      "relevance": "Why this source was used"
    }}
  ],
  "limitations": "Any gaps in available information"
}}
