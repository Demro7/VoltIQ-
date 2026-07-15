"""
db_schemas.py — SQLAlchemy ORM table definitions and Pydantic response models.

============================================================================
NOTE: This file was MISSING from both the local project and the GitHub repo.
All field names, types, and relationships below were **inferred from usage**
across the codebase (ProjectModel.py, ChunkModel.py, AssetModel.py,
NLPController.py, data.py route, nlp.py route, VectorDBInterface.py,
QdrantDBProvider.py, PGVectorProvider.py).

If the database already exists with a different schema, adjust the column
names / types here to match.  Grep for the field name in the codebase to
see every place it is referenced.
============================================================================
"""

from sqlalchemy import Column, Integer, String, Text, JSON, ForeignKey, DateTime, func
from sqlalchemy.orm import DeclarativeBase
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ─── SQLAlchemy Base ─────────────────────────────────────────────────────────

class Base(DeclarativeBase):
    pass


# ─── Project Table ───────────────────────────────────────────────────────────
# Inferred from:
#   - ProjectModel.create_project()          → session.add(project)
#   - ProjectModel.get_project_or_create_one → Project(project_id=project_id)
#   - NLPController.create_collection_name   → project.project_id
#   - nlp.py / data.py routes               → project.project_id

class Project(Base):
    __tablename__ = "projects"

    # Primary key — inferred from ProjectModel queries using Project.project_id
    project_id = Column(Integer, primary_key=True, autoincrement=True)

    # Timestamp — inferred as standard practice; no direct usage found
    created_at = Column(DateTime, server_default=func.now(), nullable=True)


# ─── DataChunk Table ─────────────────────────────────────────────────────────
# Inferred from:
#   - ChunkModel.insert_many_chunks → session.add_all(chunks)
#   - data.py route                 → DataChunk(chunk_text=..., chunk_metadata=...,
#                                               chunk_order=..., chunk_project_id=...,
#                                               chunk_asset_id=...)
#   - ChunkModel.get_unindexed_*    → DataChunk.is_indexed == 0
#   - ChunkModel.mark_chunks_as_indexed → update(...).values(is_indexed=1)
#   - ChunkModel.delete_chunks_by_project_id → DataChunk.chunk_project_id
#   - NLPController.index_into_vector_db → c.chunk_text, c.chunk_metadata, chunk_id
#   - PGVectorProvider.create_collection → FOREIGN KEY (chunk_id) REFERENCES chunks(chunk_id)

class DataChunk(Base):
    __tablename__ = "chunks"

    # Primary key — inferred from ChunkModel queries & PGVector FK reference
    chunk_id = Column(Integer, primary_key=True, autoincrement=True)

    # The actual text content of the chunk — inferred from NLPController
    # accessing c.chunk_text and data.py setting chunk_text=chunk.page_content
    chunk_text = Column(Text, nullable=False)

    # Metadata dict (JSON) — inferred from NLPController accessing
    # c.chunk_metadata and data.py setting chunk_metadata=chunk.metadata
    chunk_metadata = Column(JSON, nullable=True)

    # Ordering within the file — inferred from data.py: chunk_order=i+1
    chunk_order = Column(Integer, nullable=True)

    # FK to project — inferred from ChunkModel.delete_chunks_by_project_id
    # and data.py: chunk_project_id=project.project_id
    chunk_project_id = Column(
        Integer,
        ForeignKey("projects.project_id"),
        nullable=False,
    )

    # FK to asset — inferred from data.py: chunk_asset_id=asset_id
    chunk_asset_id = Column(Integer, ForeignKey("assets.asset_id"), nullable=True)

    # Indexing flag — inferred from ChunkModel.get_unindexed_project_chunks
    # which filters DataChunk.is_indexed == 0, and mark_chunks_as_indexed
    # which sets is_indexed=1.  Default 0 = not yet embedded/indexed.
    is_indexed = Column(Integer, default=0, nullable=False)


# ─── Asset Table ─────────────────────────────────────────────────────────────
# Inferred from:
#   - AssetModel.create_asset → session.add(asset)
#   - data.py route           → Asset(asset_project_id=..., asset_type=...,
#                                     asset_name=..., asset_size=...)
#   - AssetModel.get_all_project_assets → Asset.asset_project_id, Asset.asset_type
#   - AssetModel.get_asset_record       → Asset.asset_project_id, Asset.asset_name
#   - data.py uses asset_record.asset_id, asset_record.asset_name

class Asset(Base):
    __tablename__ = "assets"

    # Primary key — inferred from data.py: asset_record.asset_id
    asset_id = Column(Integer, primary_key=True, autoincrement=True)

    # FK to project — inferred from data.py: asset_project_id=project.project_id
    asset_project_id = Column(
        Integer,
        ForeignKey("projects.project_id"),
        nullable=False,
    )

    # Type discriminator — inferred from AssetTypeEnums.FILE = "file"
    asset_type = Column(String(50), nullable=False)

    # File name on disk — inferred from data.py: asset_name=file_id
    asset_name = Column(String(255), nullable=False)

    # File size in bytes — inferred from data.py: asset_size=os.path.getsize(...)
    asset_size = Column(Integer, nullable=True)

    # Timestamp — inferred as standard practice
    created_at = Column(DateTime, server_default=func.now(), nullable=True)


# ─── Pydantic Models (Response Schemas) ──────────────────────────────────────
# Inferred from:
#   - VectorDBInterface.search_by_vector → List[RetrievedDocument]
#   - QdrantDBProvider.search_by_vector  → RetrievedDocument(score=..., text=...)
#   - PGVectorProvider.search_by_vector  → RetrievedDocument(text=..., score=...)
#   - NLPController.answer_rag_question  → doc.text
#   - nlp.py route (search_index)        → result.dict()

class RetrievedDocument(BaseModel):
    # The matched text from the vector store — inferred from QdrantDB/PGVector
    # providers setting text=result.payload["text"] / record.text
    text: str

    # Similarity score — inferred from QdrantDB setting score=result.score
    # and PGVector computing 1 - cosine_distance
    score: float
