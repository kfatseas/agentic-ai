"""Clause finder prompt for precise contract analysis."""

Find the specific clause about: {clause_query}

Documents to search:
{context_chunks}

Instructions:
1. Find the EXACT clause text (word-for-word)
2. Provide the document title and page number
3. Quote the full clause verbatim
4. Provide a brief plain-English interpretation
5. If multiple relevant clauses exist, return up to 3 most relevant
6. If no exact match found, say so explicitly (do not hallucinate)

Output JSON:
{{
  "clauses_found": [
    {{
      "document_id": "uuid",
      "document_title": "title",
      "page_number": 5,
      "exact_text": "Full verbatim clause text here...",
      "interpretation": "Plain English explanation",
      "confidence": 0.95
    }}
  ],
  "search_strategy": "How you identified these clauses",
  "not_found_reason": "If nothing found, why?"
}}
