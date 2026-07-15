"""
Route request schemas — Pydantic models for data processing endpoints.

NOTE: This file was MISSING from both the local project and the GitHub repo.
Fields inferred from usage in routes/data.py (ProcessRequest).
"""

from pydantic import BaseModel
from typing import Optional


class ProcessRequest(BaseModel):
    """Request body for POST /api/v1/data/process/{project_id}.

    Fields inferred from routes/data.py:
      - process_request.file_id   → optional single file to process
      - process_request.chunk_size → passed to ProcessController.process_file_content
      - process_request.overlap_size → passed to ProcessController.process_file_content
      - process_request.do_reset  → if 1, deletes existing chunks + vector collection
    """
    file_id: Optional[str] = None
    chunk_size: int = 1000
    overlap_size: int = 200
    do_reset: int = 0
