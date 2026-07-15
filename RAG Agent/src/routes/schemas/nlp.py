"""
NLP route request schemas — Pydantic models for NLP/RAG endpoints.

NOTE: This file was MISSING from both the local project and the GitHub repo.
Fields inferred from usage in routes/nlp.py (PushRequest, SearchRequest).
"""

from pydantic import BaseModel
from typing import Optional, List


class PushRequest(BaseModel):
    """Request body for POST /api/v1/nlp/index/push/{project_id}.

    Fields inferred from routes/nlp.py:
      - push_request.do_reset → if truthy, resets the vector collection and
                                  marks all chunks as unindexed
    """
    do_reset: int = 0


class SearchRequest(BaseModel):
    """Request body for POST /api/v1/nlp/index/search/{project_id}
    and POST /api/v1/nlp/index/answer/{project_id}.

    Fields inferred from routes/nlp.py:
      - search_request.text         → the user's query string
      - search_request.limit        → max number of retrieved documents
      - search_request.chat_history → previous conversation turns for context
                                       (list of {"role": "user"|"bot", "text": "..."})
    """
    text: str
    limit: int = 5
    chat_history: Optional[List[dict]] = None
