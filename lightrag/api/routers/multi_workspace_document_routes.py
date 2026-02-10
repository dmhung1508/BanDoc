"""
Multi-workspace document listing routes.

This module provides document listing endpoints that support workspace isolation.
"""

from typing import Optional
import asyncio
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from lightrag.utils import logger
from lightrag.api.utils_api import get_combined_auth_dependency

router = APIRouter(tags=["documents"])


# Request/Response models
class DocumentsRequest(BaseModel):
    status_filter: Optional[str] = Field(None, description="Filter by status")
    page: int = Field(1, ge=1, description="Page number")
    page_size: int = Field(20, ge=1, le=100, description="Items per page")
    sort_field: str = Field("updated_at", description="Sort field")
    sort_direction: str = Field("desc", description="Sort direction")


class PaginationInfo(BaseModel):
    page: int
    page_size: int
    total_count: int
    total_pages: int
    has_next: bool
    has_prev: bool


class DocStatusResponse(BaseModel):
    id: str
    content_summary: Optional[str] = None
    content_length: int = 0
    status: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    file_path: Optional[str] = None
    chunks_count: Optional[int] = None
    error: Optional[str] = None
    metadata: Optional[dict] = None


class PaginatedDocsResponse(BaseModel):
    documents: list[DocStatusResponse]
    pagination: PaginationInfo
    status_counts: dict
    workspace: str = ""


def get_workspace_from_request(request: Request) -> Optional[str]:
    """Extract workspace from HTTP request header."""
    workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()
    return workspace if workspace else None


def create_multi_workspace_document_routes(api_key: Optional[str] = None):
    """
    Create document listing routes that support multi-workspace.
    """
    combined_auth = get_combined_auth_dependency(api_key)

    @router.post(
        "/documents/paginated/workspace",
        response_model=PaginatedDocsResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def get_documents_paginated_workspace(
        request: Request,
        doc_request: DocumentsRequest,
    ) -> PaginatedDocsResponse:
        """
        Get documents with pagination for a specific workspace.
        
        Uses LIGHTRAG-WORKSPACE header to determine which workspace's documents to list.
        """
        try:
            workspace = get_workspace_from_request(request)
            
            # Get rag_manager from app state
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            if rag_manager is None:
                logger.warning("RAG Manager not found, using default RAG")
                # Fallback to default
                rag = getattr(request.app.state, 'default_rag', None)
                workspace_key = "__default__"
            else:
                rag = await rag_manager.get_rag(workspace)
                workspace_key = rag_manager._get_workspace_key(workspace)
            
            if rag is None:
                return PaginatedDocsResponse(
                    documents=[],
                    pagination=PaginationInfo(
                        page=1, page_size=doc_request.page_size,
                        total_count=0, total_pages=0,
                        has_next=False, has_prev=False
                    ),
                    status_counts={"all": 0},
                    workspace=workspace_key
                )
            
            logger.info(f"Getting documents for workspace: {workspace_key}")
            
            # Get paginated documents and status counts
            docs_task = rag.doc_status.get_docs_paginated(
                status_filter=doc_request.status_filter,
                page=doc_request.page,
                page_size=doc_request.page_size,
                sort_field=doc_request.sort_field,
                sort_direction=doc_request.sort_direction,
            )
            status_counts_task = rag.doc_status.get_all_status_counts()
            
            # Execute both queries in parallel
            (documents_with_ids, total_count), status_counts = await asyncio.gather(
                docs_task, status_counts_task
            )
            
            # Calculate pagination info
            total_pages = (total_count + doc_request.page_size - 1) // doc_request.page_size if total_count > 0 else 0
            
            # Convert documents to response format
            doc_responses = []
            for doc_id, doc in documents_with_ids:
                # Handle created_at - could be datetime or string
                created_at = doc.created_at
                if created_at and hasattr(created_at, 'isoformat'):
                    created_at = created_at.isoformat()
                
                # Handle updated_at - could be datetime or string
                updated_at = doc.updated_at
                if updated_at and hasattr(updated_at, 'isoformat'):
                    updated_at = updated_at.isoformat()
                
                doc_responses.append(
                    DocStatusResponse(
                        id=doc_id,
                        content_summary=doc.content_summary,
                        content_length=doc.content_length,
                        status=doc.status,
                        created_at=created_at,
                        updated_at=updated_at,
                        file_path=doc.file_path,
                        chunks_count=doc.chunks_count,
                        error=doc.error_msg,
                        metadata=doc.metadata
                    )
                )
            
            return PaginatedDocsResponse(
                documents=doc_responses,
                pagination=PaginationInfo(
                    page=doc_request.page,
                    page_size=doc_request.page_size,
                    total_count=total_count,
                    total_pages=total_pages,
                    has_next=doc_request.page < total_pages,
                    has_prev=doc_request.page > 1
                ),
                status_counts=status_counts,
                workspace=workspace_key
            )
            
        except Exception as e:
            logger.error(f"Error getting documents: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return PaginatedDocsResponse(
                documents=[],
                pagination=PaginationInfo(
                    page=1, page_size=doc_request.page_size,
                    total_count=0, total_pages=0,
                    has_next=False, has_prev=False
                ),
                status_counts={"all": 0},
                workspace=""
            )

    @router.get(
        "/documents/status_counts/workspace",
        dependencies=[Depends(combined_auth)],
    )
    async def get_status_counts_workspace(request: Request) -> dict:
        """Get document status counts for a specific workspace."""
        try:
            workspace = get_workspace_from_request(request)
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            
            if rag_manager is None:
                return {"all": 0}
            
            rag = await rag_manager.get_rag(workspace)
            return await rag.doc_status.get_all_status_counts()
            
        except Exception as e:
            logger.error(f"Error getting status counts: {str(e)}")
            return {"all": 0}

    return router
